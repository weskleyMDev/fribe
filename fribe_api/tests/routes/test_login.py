from fastapi import status
from httpx2 import ASGITransport, AsyncClient
import pytest
from redis.asyncio import Redis

from fribe_api.v1.core.constants import MAX_SESSION, MIN_LENGTH
from fribe_api.v1.core.secutiry import hash_token
from fribe_api.v1.database.settings import settings
from fribe_api.v1.main import app


@pytest.mark.asyncio
async def test_login_creates_session_cookie(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert "csrf_token" in data
    assert data["csrf_token"]

    assert "access_token" not in data
    assert settings.SESSION_COOKIE_ID.get_secret_value() not in data

    cookie = response.cookies.get(
        settings.SESSION_COOKIE_ID.get_secret_value()
    )

    assert cookie is not None

    cookie_header = response.headers.get("set-cookie", "").lower()

    assert "httponly" in cookie_header
    assert f"samesite={settings.SESSION_COOKIE_SAMESITE}" in cookie_header

    assert f"max-age={settings.SESSION_EXPIRE_MINUTES * 60}" in cookie_header


@pytest.mark.asyncio
async def test_login_does_not_expose_session_id(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    cookie_session_id = response.cookies.get(
        settings.SESSION_COOKIE_ID.get_secret_value()
    )

    assert cookie_session_id is not None

    assert cookie_session_id not in str(data)

    assert "session_id" not in data
    assert "session_ref" not in data
    assert "access_token" not in data


@pytest.mark.asyncio
async def test_authenticated_request_with_session_cookie(
    authenticated_test_client: AsyncClient,
):
    response = await authenticated_test_client.get("/api/v1/users/me")

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_authenticated_request_without_cookie(
    test_client: AsyncClient,
):
    response = await test_client.get("/api/v1/users/me")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_authenticated_request_without_csrf_token(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.pop("X-CSRF-Token")

    response = await authenticated_test_client.post("/api/v1/auth/logout")

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["message"] == "Invalid CSRF Token"


@pytest.mark.asyncio
async def test_authenticated_request_with_invalid_csrf_token(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.update(
        {
            "X-CSRF-Token": "invalid-csrf-token",
        }
    )

    response = await authenticated_test_client.post("/api/v1/auth/logout")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["message"] == "Invalid CSRF Token"


@pytest.mark.asyncio
async def test_authenticated_request_with_invalid_origin(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.update(
        {
            "Origin": "https://malicious.example",
        }
    )

    response = await authenticated_test_client.post("/api/v1/auth/logout")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["message"] == "Invalid request origin"


@pytest.mark.asyncio
async def test_login_after_revoking_session(
    authenticated_test_client: AsyncClient,
    auth_test_user: dict,
    test_client: AsyncClient,
):
    # Cria duas sessões adicionais.
    clients = []

    try:
        for _ in range(2):
            client = AsyncClient(
                transport=ASGITransport(app=app),
                base_url="http://test",
                headers={"Origin": settings.FRONTEND_ORIGIN},
            )
            clients.append(client)

            response = await client.post(
                "/api/v1/auth/login",
                data={
                    "username": auth_test_user["email"],
                    "password": auth_test_user["password"],
                },
            )

            assert response.status_code == status.HTTP_200_OK

            csrf_token = response.json()["csrf_token"]

            client.headers.update(
                {
                    "X-CSRF-Token": csrf_token,
                }
            )

        # Confirma o limite de três sessões.
        response = await clients[0].get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == MAX_SESSION

        session_ref = response.json()[0]["session_ref"]

        # Revoga uma sessão.
        response = await clients[0].delete(
            f"/api/v1/auth/sessions/{session_ref}"
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Agora um novo login deve ser permitido.
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["csrf_token"]

    finally:
        for client in clients:
            await client.aclose()


@pytest.mark.asyncio
async def test_expired_session_cannot_authenticate(
    authenticated_test_client: AsyncClient,
    test_redis: Redis,
):
    session_id = authenticated_test_client.cookies.get(
        settings.SESSION_COOKIE_ID.get_secret_value()
    )

    assert session_id is not None

    session_hash = hash_token(session_id)

    # Remove a sessão diretamente do Redis.
    await test_redis.delete(f"session:{session_hash}")

    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_csrf_token_from_another_session_is_rejected(
    authenticated_test_client: AsyncClient,
    auth_test_user: dict,
):
    second_client = AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"Origin": settings.FRONTEND_ORIGIN},
    )

    original_csrf_token = authenticated_test_client.headers["X-CSRF-Token"]

    try:
        login_response = await second_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        second_csrf_token = login_response.json()["csrf_token"]

        authenticated_test_client.headers["X-CSRF-Token"] = second_csrf_token

        response = await authenticated_test_client.post("/api/v1/auth/logout")

        assert response.status_code == status.HTTP_403_FORBIDDEN

        authenticated_test_client.headers["X-CSRF-Token"] = original_csrf_token

        response = await authenticated_test_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == MIN_LENGTH

    finally:
        authenticated_test_client.headers["X-CSRF-Token"] = original_csrf_token
        await second_client.aclose()
