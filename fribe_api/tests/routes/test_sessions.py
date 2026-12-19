from uuid import uuid4

from fastapi import status
from httpx2 import ASGITransport, AsyncClient
import pytest

from fribe_api.v1.core.constants import MAX_SESSION, MIN_LENGTH
from fribe_api.v1.database.settings import settings
from fribe_api.v1.main import app


@pytest.mark.asyncio
async def test_list_active_sessions(
    authenticated_test_client: AsyncClient,
):
    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK

    sessions = response.json()

    assert len(sessions) == 1

    session = sessions[0]

    assert "session_ref" in session
    assert "created_at" in session
    assert "expires_at" in session

    assert "session_id" not in session
    assert "session_id_hash" not in session
    assert "csrf_token" not in session
    assert "csrf_token_hash" not in session


@pytest.mark.asyncio
async def test_revoke_session(
    authenticated_test_client: AsyncClient,
    test_client: AsyncClient,
    auth_test_user: dict,
):
    # Cria uma segunda sessão para o mesmo usuário.
    login_response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert login_response.status_code == status.HTTP_200_OK

    second_csrf_token = login_response.json()["csrf_token"]

    test_client.headers.update(
        {
            "Origin": settings.FRONTEND_ORIGIN,
            "X-CSRF-Token": second_csrf_token,
        }
    )

    # Consulta as sessões utilizando a segunda sessão.
    response = await test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK

    sessions = response.json()
    assert len(sessions) == MIN_LENGTH

    # Identifica a primeira sessão.
    first_session = sessions[0]

    # Revoga a primeira sessão.
    response = await test_client.delete(
        f"/api/v1/auth/sessions/{first_session['session_ref']}"
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT

    # Consulta novamente utilizando a segunda sessão.
    response = await test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1

    remaining_session = response.json()[0]

    assert remaining_session["session_ref"] != first_session["session_ref"]


@pytest.mark.asyncio
async def test_revoke_all_sessions(
    authenticated_test_client: AsyncClient,
    test_client: AsyncClient,
    auth_test_user: dict,
):
    # Cria uma segunda sessão para o mesmo usuário.
    login_response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert login_response.status_code == status.HTTP_200_OK

    second_csrf_token = login_response.json()["csrf_token"]

    test_client.headers.update(
        {
            "Origin": settings.FRONTEND_ORIGIN,
            "X-CSRF-Token": second_csrf_token,
        }
    )

    # Confirma que existem duas sessões.
    response = await test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == MIN_LENGTH

    # Revoga todas as sessões.
    response = await test_client.delete("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    # A sessão utilizada para a requisição também foi revogada.
    response = await test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED

    # A sessão original também não deve mais autenticar.
    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_revoke_nonexistent_session(
    authenticated_test_client: AsyncClient,
):
    session_ref = uuid4()

    response = await authenticated_test_client.delete(
        f"/api/v1/auth/sessions/{session_ref}"
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND

    # A sessão autenticada continua válida.
    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_user_cannot_revoke_another_users_session(
    authenticated_test_client: AsyncClient,
    second_auth_test_user: dict,
    test_redis,
):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"Origin": settings.FRONTEND_ORIGIN},
    ) as second_client:
        # Login do segundo usuário.
        login_response = await second_client.post(
            "/api/v1/auth/login",
            data={
                "username": second_auth_test_user["email"],
                "password": second_auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        csrf_token = login_response.json()["csrf_token"]

        second_client.headers.update(
            {
                "X-CSRF-Token": csrf_token,
            }
        )

        # Consulta as sessões do segundo usuário.
        response = await second_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK

        sessions = response.json()
        assert len(sessions) == 1

        session_ref = sessions[0]["session_ref"]

        # Primeiro usuário tenta revogar a sessão do segundo.
        response = await authenticated_test_client.delete(
            f"/api/v1/auth/sessions/{session_ref}"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

        # Segundo usuário continua autenticado.
        response = await second_client.get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1

        assert response.json()[0]["session_ref"] == session_ref


@pytest.mark.asyncio
async def test_session_limit(
    authenticated_test_client: AsyncClient,
    auth_test_user: dict,
    test_client: AsyncClient,
):
    clients = [authenticated_test_client]

    try:
        # Cria mais duas sessões para o mesmo usuário.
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

        # Confirma que existem três sessões.
        response = await clients[1].get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == MAX_SESSION

        # A quarta tentativa deve ser recusada.
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_409_CONFLICT

        # O limite continua sendo três.
        response = await clients[1].get("/api/v1/auth/sessions")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == MAX_SESSION

    finally:
        for client in clients[1:]:
            await client.aclose()


@pytest.mark.asyncio
async def test_revoke_all_sessions_deletes_current_cookie(
    authenticated_test_client: AsyncClient,
):
    response = await authenticated_test_client.delete("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    cookie = response.headers.get("set-cookie")

    assert cookie is not None
    assert settings.SESSION_COOKIE_ID.get_secret_value() in cookie
    assert "Max-Age=0" in cookie or "expires=" in cookie.lower()

    assert settings.SESSION_COOKIE_ID.get_secret_value() not in (
        authenticated_test_client.cookies
    )


@pytest.mark.asyncio
async def test_user_can_only_list_own_sessions(
    authenticated_test_client: AsyncClient,
    second_auth_test_user: dict,
):
    second_client = AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers={"Origin": settings.FRONTEND_ORIGIN},
    )

    try:
        login_response = await second_client.post(
            "/api/v1/auth/login",
            data={
                "username": second_auth_test_user["email"],
                "password": second_auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        second_csrf_token = login_response.json()["csrf_token"]

        second_client.headers.update(
            {
                "X-CSRF-Token": second_csrf_token,
            }
        )

        # Lista as sessões do primeiro usuário.
        first_response = await authenticated_test_client.get(
            "/api/v1/auth/sessions"
        )

        # Lista as sessões do segundo usuário.
        second_response = await second_client.get("/api/v1/auth/sessions")

        assert first_response.status_code == status.HTTP_200_OK
        assert second_response.status_code == status.HTTP_200_OK

        first_sessions = first_response.json()
        second_sessions = second_response.json()

        assert len(first_sessions) == 1
        assert len(second_sessions) == 1

        assert (
            first_sessions[0]["session_ref"]
            != second_sessions[0]["session_ref"]
        )

    finally:
        await second_client.aclose()
