from fastapi import status
from httpx2 import ASGITransport, AsyncClient
import pytest

from fribe_api.v1.core.constants import MIN_LENGTH
from fribe_api.v1.database.settings import settings
from fribe_api.v1.main import app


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
    assert response.json()["detail"] == "Invalid CSRF Token"


@pytest.mark.asyncio
async def test_logout_revokes_session(
    authenticated_test_client: AsyncClient,
):
    session_cookie = settings.SESSION_COOKIE_ID.get_secret_value()

    assert authenticated_test_client.cookies.get(session_cookie)

    response = await authenticated_test_client.post("/api/v1/auth/logout")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    assert authenticated_test_client.cookies.get(session_cookie) is None

    user_response = await authenticated_test_client.get("/api/v1/users/me")

    assert user_response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_logout_without_session_cookie(
    test_client: AsyncClient,
):
    response = await test_client.post(
        "/api/v1/auth/logout",
        headers={
            "Origin": settings.FRONTEND_ORIGIN,
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_logout_only_revokes_current_session(
    authenticated_test_client: AsyncClient,
    auth_test_user: dict,
):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"Origin": settings.FRONTEND_ORIGIN},
    ) as second_client:
        # Cria uma segunda sessão.
        login_response = await second_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        second_client.headers.update(
            {
                "X-CSRF-Token": login_response.json()["csrf_token"],
            }
        )

        # Realiza logout na primeira sessão.
        response = await authenticated_test_client.post("/api/v1/auth/logout")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # A primeira sessão não deve mais autenticar.
        response = await authenticated_test_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

        # A segunda sessão continua válida.
        response = await second_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_logout_without_csrf_token(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers.pop("X-CSRF-Token", None)

    response = await authenticated_test_client.post("/api/v1/auth/logout")

    assert response.status_code == status.HTTP_403_FORBIDDEN

    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_logout_only_revokes_current_session_with_multiple_sessions(
    authenticated_test_client: AsyncClient,
    auth_test_user: dict,
):
    # Cria uma segunda sessão para o mesmo usuário.
    second_client = AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"Origin": settings.FRONTEND_ORIGIN},
    )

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

        second_client.headers.update(
            {
                "X-CSRF-Token": second_csrf_token,
            }
        )

        # Confirma que existem duas sessões.
        response = await authenticated_test_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == MIN_LENGTH

        # Revoga somente a sessão do primeiro cliente.
        response = await authenticated_test_client.post("/api/v1/auth/logout")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # A segunda sessão continua ativa.
        response = await second_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1

        # A segunda sessão continua autenticada.
        response = await second_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1

    finally:
        await second_client.aclose()


@pytest.mark.asyncio
async def test_logout_deletes_session_cookie(
    authenticated_test_client: AsyncClient,
):
    response = await authenticated_test_client.post("/api/v1/auth/logout")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    cookie = response.headers.get("set-cookie")

    assert cookie is not None
    assert settings.SESSION_COOKIE_ID.get_secret_value() in cookie
    assert "Max-Age=0" in cookie or "expires=" in cookie.lower()

    assert settings.SESSION_COOKIE_ID.get_secret_value() not in (
        authenticated_test_client.cookies
    )


@pytest.mark.asyncio
async def test_logout_with_invalid_origin(
    authenticated_test_client: AsyncClient,
):
    authenticated_test_client.headers["Origin"] = "https://malicious.example"

    response = await authenticated_test_client.post("/api/v1/auth/logout")

    assert response.status_code == status.HTTP_403_FORBIDDEN

    # Restaura a origem válida para verificar a sessão.
    authenticated_test_client.headers["Origin"] = settings.FRONTEND_ORIGIN

    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1
