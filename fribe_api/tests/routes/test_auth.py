import asyncio
import uuid
from redis.exceptions import RedisError
from fastapi import status
from httpx import AsyncClient
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from fribe_api.v1.core.constants import (
    MAX_SESSION,
    MIN_LENGTH,
    TEST_SESSIONS_REJECTED,
)
from fribe_api.v1.main import app
from fribe_api.v1.core.dependencies import login_rate_limit
from fribe_api.v1.core.secutiry import decode_access_token, hash_password
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.user import User
from fribe_api.v1.core.dependencies import get_current_user
from fribe_api.v1.schemas.rate_limit import RateLimitResult
from fribe_api.v1.services.rate_limit import RateLimitService
from fribe_api.v1.services.user import UserService


@pytest.mark.asyncio
async def test_login(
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

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) > 0


@pytest.mark.asyncio
async def test_logout(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_redis,
):
    # Realiza login.
    login_response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert login_response.status_code == status.HTTP_200_OK

    access_token = login_response.json()["access_token"]

    payload = decode_access_token(access_token)
    jti = payload["jti"]

    # Confirma que a sessão existe.
    assert await test_redis.exists(f"session:{jti}") == 1

    # Executa logout.
    logout_response = await test_client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert logout_response.status_code == status.HTTP_204_NO_CONTENT

    # Confirma a remoção da sessão.
    assert await test_redis.exists(f"session:{jti}") == 0

    # Confirma que o índice também foi atualizado.
    assert not await test_redis.sismember(
        f"user_sessions:{auth_test_user['id']}",
        jti,
    )

    # O mesmo token não deve mais autenticar.
    sessions_response = await test_client.get(
        "/api/v1/auth/sessions",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert sessions_response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_list_sessions(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    tokens = []

    # Cria duas sessões por meio de dois logins.
    for _ in range(2):
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK

        tokens.append(response.json()["access_token"])

    # Consulta as sessões usando o primeiro token.
    response = await test_client.get(
        "/api/v1/auth/sessions",
        headers={"Authorization": f"Bearer {tokens[0]}"},
    )

    assert response.status_code == status.HTTP_200_OK

    sessions = response.json()

    assert len(sessions) == MIN_LENGTH

    for session in sessions:
        assert "jti" in session
        assert "created_at" in session
        assert "expires_at" in session

    returned_jtis = {session["jti"] for session in sessions}

    assert len(returned_jtis) == MIN_LENGTH


@pytest.mark.asyncio
async def test_revoke_session(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_redis,
):
    # Cria duas sessões.
    tokens = []

    for _ in range(2):
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK
        tokens.append(response.json()["access_token"])

    first_jti = decode_access_token(tokens[0])["jti"]
    second_jti = decode_access_token(tokens[1])["jti"]

    # Revoga somente a primeira sessão.
    response = await test_client.delete(
        f"/api/v1/auth/sessions/{first_jti}",
        headers={"Authorization": f"Bearer {tokens[1]}"},
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT

    # Primeira sessão removida.
    assert await test_redis.exists(f"session:{first_jti}") == 0

    # Segunda sessão continua ativa.
    assert await test_redis.exists(f"session:{second_jti}") == 1

    # O índice contém somente a segunda sessão.
    sessions = await test_redis.smembers(
        f"user_sessions:{auth_test_user['id']}"
    )

    assert sessions == {second_jti}

    # O primeiro token não pode mais autenticar.
    revoked_response = await test_client.get(
        "/api/v1/auth/sessions",
        headers={"Authorization": f"Bearer {tokens[0]}"},
    )

    assert revoked_response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_cannot_revoke_another_users_session(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_session_factory,
    test_redis,
):
    # Cria um segundo usuário.
    another_email = f"another-{uuid.uuid4().hex}@example.com"
    another_password = "TestPassword123"

    async with UnitOfWork(test_session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == RoleType.USER.value)
        )
        role = result.scalar_one()

        another_user = User(
            name="Outro Usuário",
            email=another_email,
            password=hash_password(another_password),
            role_id=role.id,
        )

        uow.session.add(another_user)

    # Primeiro usuário realiza login.
    first_login = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    first_token = first_login.json()["access_token"]

    first_jti = decode_access_token(first_token)["jti"]

    # Segundo usuário realiza login.
    second_login = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": another_email,
            "password": another_password,
        },
    )

    assert second_login.status_code == status.HTTP_200_OK

    second_token = second_login.json()["access_token"]

    # Segundo usuário tenta revogar a sessão do primeiro.
    response = await test_client.delete(
        f"/api/v1/auth/sessions/{first_jti}",
        headers={"Authorization": f"Bearer {second_token}"},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND

    # A sessão do primeiro usuário continua ativa.
    assert await test_redis.exists(f"session:{first_jti}") == 1

    assert await test_redis.sismember(
        f"user_sessions:{auth_test_user['id']}",
        first_jti,
    )


@pytest.mark.asyncio
async def test_revoke_all_sessions(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_redis,
):
    tokens = []

    # Cria três sessões.
    for _ in range(3):
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK

        tokens.append(response.json()["access_token"])

    jtis = [decode_access_token(token)["jti"] for token in tokens]

    # Confirma as três sessões.
    assert (
        len(await test_redis.smembers(f"user_sessions:{auth_test_user['id']}"))
        == MAX_SESSION
    )

    # Revoga todas as sessões usando o primeiro token.
    response = await test_client.delete(
        "/api/v1/auth/sessions",
        headers={"Authorization": f"Bearer {tokens[0]}"},
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT

    # Todas as sessões devem desaparecer.
    for jti in jtis:
        assert await test_redis.exists(f"session:{jti}") == 0

    # O índice também deve desaparecer.
    assert (
        await test_redis.exists(f"user_sessions:{auth_test_user['id']}") == 0
    )

    # Todos os tokens devem ser rejeitados.
    for token in tokens:
        response = await test_client.get(
            "/api/v1/auth/sessions",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_login_rejects_fourth_session(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_redis,
):
    tokens = []

    # Cria as três sessões permitidas.
    for _ in range(3):
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK
        tokens.append(response.json()["access_token"])

    # Confirma as três sessões.
    sessions_key = f"user_sessions:{auth_test_user['id']}"

    assert await test_redis.scard(sessions_key) == MAX_SESSION

    # A quarta tentativa deve ser rejeitada.
    response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert response.status_code == status.HTTP_409_CONFLICT

    assert response.json()["detail"] == (
        "Maximum number of simultaneous sessions reached. "
        "Please revoke an existing session before logging in."
    )

    # Nenhuma sessão adicional deve ter sido criada.
    assert await test_redis.scard(sessions_key) == MAX_SESSION


@pytest.mark.asyncio
async def test_login_after_revoking_session(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_redis,
):

    tokens = []

    # Preenche o limite de três sessões.
    for _ in range(3):
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK
        tokens.append(response.json()["access_token"])

    first_jti = decode_access_token(tokens[0])["jti"]

    # Revoga uma sessão.
    revoke_response = await test_client.delete(
        f"/api/v1/auth/sessions/{first_jti}",
        headers={"Authorization": f"Bearer {tokens[1]}"},
    )

    assert revoke_response.status_code == status.HTTP_204_NO_CONTENT

    # Realiza um novo login.
    login_response = await test_client.post(
        "/api/v1/auth/login",
        data={
            "username": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert login_response.status_code == status.HTTP_200_OK

    new_token = login_response.json()["access_token"]
    new_jti = decode_access_token(new_token)["jti"]

    # A quantidade continua limitada a três.
    sessions_key = f"user_sessions:{auth_test_user['id']}"

    assert await test_redis.scard(sessions_key) == MAX_SESSION

    # A sessão revogada continua inexistente.
    assert await test_redis.exists(f"session:{first_jti}") == 0

    # A nova sessão existe.
    assert await test_redis.exists(f"session:{new_jti}") == 1


@pytest.mark.asyncio
async def test_concurrent_login_respects_session_limit(
    concurrency_test_client: AsyncClient,
    concurrency_auth_test_user: dict,
    test_redis,
):
    async def login():
        return await concurrency_test_client.post(
            "/api/v1/auth/login",
            data={
                "username": concurrency_auth_test_user["email"],
                "password": concurrency_auth_test_user["password"],
            },
        )

    responses = await asyncio.gather(*(login() for _ in range(10)))

    successful = [
        response
        for response in responses
        if response.status_code == status.HTTP_200_OK
    ]

    rejected = [
        response
        for response in responses
        if response.status_code == status.HTTP_409_CONFLICT
    ]

    assert len(successful) == MAX_SESSION
    assert len(rejected) == TEST_SESSIONS_REJECTED

    sessions_key = f"user_sessions:{concurrency_auth_test_user['id']}"

    assert await test_redis.scard(sessions_key) == MAX_SESSION


@pytest.mark.asyncio
async def test_login_rate_limit(
    test_client: AsyncClient,
):
    responses = []

    for _ in range(6):
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": "nonexistent@example.com",
                "password": "InvalidPassword123",
            },
        )
        responses.append(response)

    assert all(
        response.status_code == status.HTTP_404_NOT_FOUND
        for response in responses[:5]
    )

    assert responses[5].status_code == status.HTTP_429_TOO_MANY_REQUESTS


@pytest.mark.asyncio
async def test_list_sessions_rate_limit(
    authenticated_test_client: AsyncClient,
):
    responses = []

    for _ in range(31):
        response = await authenticated_test_client.get("/api/v1/auth/sessions")
        responses.append(response)

    assert all(
        response.status_code == status.HTTP_200_OK
        for response in responses[:30]
    )

    assert responses[30].status_code == status.HTTP_429_TOO_MANY_REQUESTS


@pytest.mark.asyncio
async def test_list_sessions_rate_limit_is_isolated_per_user(
    test_client: AsyncClient,
    auth_test_user: dict,
    test_session_factory: async_sessionmaker[AsyncSession],
):
    async def authenticate(user: dict) -> str:
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": user["email"],
                "password": user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK

        return response.json()["access_token"]

    user_a_token = await authenticate(auth_test_user)

    # Cria um segundo usuário utilizando a mesma fixture de criação.
    second_user_email = f"auth-{uuid.uuid4().hex}@example.com"
    second_user_password = "TestPassword123"

    async with UnitOfWork(test_session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == RoleType.USER.value)
        )
        role = result.scalar_one()

        second_user = User(
            name="Segundo Usuário Teste",
            email=second_user_email,
            password=hash_password(second_user_password),
            role_id=role.id,
        )

        uow.session.add(second_user)

    user_b_token = await authenticate(
        {
            "email": second_user_email,
            "password": second_user_password,
        }
    )

    for _ in range(30):
        response = await test_client.get(
            "/api/v1/auth/sessions",
            headers={"Authorization": f"Bearer {user_a_token}"},
        )
        assert response.status_code == status.HTTP_200_OK

    # Usuário A atingiu seu limite.
    response_a = await test_client.get(
        "/api/v1/auth/sessions",
        headers={"Authorization": f"Bearer {user_a_token}"},
    )
    assert response_a.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    # Usuário B ainda possui seu próprio limite.
    for _ in range(30):
        response = await test_client.get(
            "/api/v1/auth/sessions",
            headers={"Authorization": f"Bearer {user_b_token}"},
        )
        assert response.status_code == status.HTTP_200_OK

    response_b = await test_client.get(
        "/api/v1/auth/sessions",
        headers={"Authorization": f"Bearer {user_b_token}"},
    )
    assert response_b.status_code == status.HTTP_429_TOO_MANY_REQUESTS


@pytest.mark.asyncio
async def test_rate_limit_headers(
    authenticated_test_client: AsyncClient,
):
    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_200_OK

    assert response.headers["X-RateLimit-User-Limit"] == "30"
    assert response.headers["X-RateLimit-User-Remaining"] == "29"
    assert "X-RateLimit-User-Reset" in response.headers


@pytest.mark.asyncio
async def test_rate_limit_headers_when_exceeded(
    authenticated_test_client: AsyncClient,
):
    for _ in range(30):
        response = await authenticated_test_client.get("/api/v1/auth/sessions")
        assert response.status_code == status.HTTP_200_OK

    response = await authenticated_test_client.get("/api/v1/auth/sessions")

    assert response.headers["X-RateLimit-User-Limit"] == "30"
    assert response.headers["X-RateLimit-User-Remaining"] == "0"
    assert "X-RateLimit-User-Reset" in response.headers
    assert "Retry-After" in response.headers


@pytest.mark.asyncio
async def test_logout_rate_limit(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    async def disable_login_rate_limit():
        pass

    app.dependency_overrides[login_rate_limit] = (
        disable_login_rate_limit
    )

    try:
        for attempt in range(10):
            login_response = await test_client.post(
                "/api/v1/auth/login",
                data={
                    "username": auth_test_user["email"],
                    "password": auth_test_user["password"],
                },
            )

            assert login_response.status_code == status.HTTP_200_OK

            token = login_response.json()["access_token"]

            logout_response = await test_client.post(
                "/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {token}"},
            )

            assert (
                logout_response.status_code
                == status.HTTP_204_NO_CONTENT
            )

        # Obtém mais um token válido.
        login_response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        token = login_response.json()["access_token"]

        # A 11ª operação deve ser bloqueada.
        response = await test_client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert (
            response.status_code
            == status.HTTP_429_TOO_MANY_REQUESTS
        )

    finally:
        app.dependency_overrides.pop(login_rate_limit, None)


@pytest.mark.asyncio
async def test_revoke_session_rate_limit(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    async def disable_login_rate_limit():
        pass

    app.dependency_overrides[login_rate_limit] = (
        disable_login_rate_limit
    )

    try:
        for _ in range(10):
            login_response = await test_client.post(
                "/api/v1/auth/login",
                data={
                    "username": auth_test_user["email"],
                    "password": auth_test_user["password"],
                },
            )

            assert login_response.status_code == status.HTTP_200_OK

            token = login_response.json()["access_token"]

            sessions_response = await test_client.get(
                "/api/v1/auth/sessions",
                headers={"Authorization": f"Bearer {token}"},
            )

            assert sessions_response.status_code == status.HTTP_200_OK

            jti = sessions_response.json()[0]["jti"]

            revoke_response = await test_client.delete(
                f"/api/v1/auth/sessions/{jti}",
                headers={"Authorization": f"Bearer {token}"},
            )

            assert (
                revoke_response.status_code
                == status.HTTP_204_NO_CONTENT
            )

        # Criar mais uma sessão para a 11ª tentativa.
        login_response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        token = login_response.json()["access_token"]

        sessions_response = await test_client.get(
            "/api/v1/auth/sessions",
            headers={"Authorization": f"Bearer {token}"},
        )

        jti = sessions_response.json()[0]["jti"]

        response = await test_client.delete(
            f"/api/v1/auth/sessions/{jti}",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    finally:
        app.dependency_overrides.pop(login_rate_limit, None)


@pytest.mark.asyncio
async def test_revoke_all_sessions_rate_limit(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    async def disable_login_rate_limit():
        pass

    app.dependency_overrides[login_rate_limit] = (
        disable_login_rate_limit
    )

    try:
        for _ in range(5):
            login_response = await test_client.post(
                "/api/v1/auth/login",
                data={
                    "username": auth_test_user["email"],
                    "password": auth_test_user["password"],
                },
            )

            assert login_response.status_code == status.HTTP_200_OK

            token = login_response.json()["access_token"]

            response = await test_client.delete(
                "/api/v1/auth/sessions",
                headers={"Authorization": f"Bearer {token}"},
            )

            assert (
                response.status_code
                == status.HTTP_204_NO_CONTENT
            )

        # Criar uma nova sessão para a sexta tentativa.
        login_response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": auth_test_user["email"],
                "password": auth_test_user["password"],
            },
        )

        assert login_response.status_code == status.HTTP_200_OK

        token = login_response.json()["access_token"]

        response = await test_client.delete(
            "/api/v1/auth/sessions",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    finally:
        app.dependency_overrides.pop(login_rate_limit, None)


@pytest.mark.asyncio
async def test_revoke_session_rate_limit_is_isolated_per_user(
    test_client: AsyncClient,
    auth_test_user: dict,
    second_auth_test_user: dict,
):
    async def authenticate(user: dict) -> str:
        response = await test_client.post(
            "/api/v1/auth/login",
            data={
                "username": user["email"],
                "password": user["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK

        return response.json()["access_token"]

    user_a_token = await authenticate(auth_test_user)
    user_b_token = await authenticate(second_auth_test_user)

    # Consome as 10 operações do usuário A.
    for _ in range(10):
        sessions_response = await test_client.get(
            "/api/v1/auth/sessions",
            headers={"Authorization": f"Bearer {user_a_token}"},
        )

        assert sessions_response.status_code == status.HTTP_200_OK

        # Não precisamos de uma sessão nova para cada operação.
        # O limite é testado com UUIDs inexistentes, mas válidos.
        jti = uuid.uuid4()

        response = await test_client.delete(
            f"/api/v1/auth/sessions/{jti}",
            headers={"Authorization": f"Bearer {user_a_token}"},
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    # Usuário A excedeu seu limite.
    response_a = await test_client.delete(
        f"/api/v1/auth/sessions/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {user_a_token}"},
    )

    assert response_a.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    # Usuário B ainda possui seu próprio limite.
    for _ in range(10):
        response_b = await test_client.delete(
            f"/api/v1/auth/sessions/{uuid.uuid4()}",
            headers={"Authorization": f"Bearer {user_b_token}"},
        )

        assert response_b.status_code == status.HTTP_404_NOT_FOUND

    response_b = await test_client.delete(
        f"/api/v1/auth/sessions/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {user_b_token}"},
    )

    assert response_b.status_code == status.HTTP_429_TOO_MANY_REQUESTS



@pytest.mark.asyncio
async def test_revoke_all_sessions_rate_limit_is_isolated_per_user(
    test_client: AsyncClient,
    auth_test_user: dict,
    second_auth_test_user: dict,
    test_session_factory: async_sessionmaker[AsyncSession],
):
    current_user_id = auth_test_user["id"]

    async def override_get_current_user():
        return await get_user_by_id(current_user_id)

    async def get_user_by_id(user_id: int):
        async with UnitOfWork(test_session_factory) as uow:
            user_service = UserService(uow.session)
            return await user_service.get_by_id(user_id)

    app.dependency_overrides[get_current_user] = (
        override_get_current_user
    )

    try:
        # Usuário A consome suas cinco operações.
        for _ in range(5):
            response = await test_client.delete(
                "/api/v1/auth/sessions",
            )

            assert response.status_code == status.HTTP_204_NO_CONTENT

        # Usuário A excede o limite.
        response_a = await test_client.delete(
            "/api/v1/auth/sessions",
        )

        assert response_a.status_code == status.HTTP_429_TOO_MANY_REQUESTS

        # Troca a identidade para o usuário B.
        async def override_user_b():
            return await get_user_by_id(second_auth_test_user["id"])

        app.dependency_overrides[get_current_user] = override_user_b

        # Usuário B possui seu próprio contador.
        for _ in range(5):
            response_b = await test_client.delete(
                "/api/v1/auth/sessions",
            )

            assert response_b.status_code == status.HTTP_204_NO_CONTENT

        response_b = await test_client.delete(
            "/api/v1/auth/sessions",
        )

        assert response_b.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    finally:
        app.dependency_overrides.pop(get_current_user, None)



@pytest.mark.asyncio
async def test_global_rate_limit_returns_503_when_redis_fails(
    test_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    async def failing_check(self, key, limit, window_seconds):
        raise RedisError("Redis unavailable")

    monkeypatch.setattr(RateLimitService, "check", failing_check)

    response = await test_client.get("/api/v1/auth/sessions")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.json() == {
        "detail": "Rate limit service temporarily unavailable"
    }
    assert response.headers["Retry-After"] == "5"



@pytest.mark.asyncio
async def test_user_rate_limit_returns_503_when_redis_fails(
    authenticated_test_client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    async def failing_check(self, key, limit, window_seconds):
        if key.startswith("rate_limit:ip"):
            return RateLimitResult(
                limit=limit,
                remaining=limit - 1,
                retry_after=60,
                exceeded=False,
            )

        raise RedisError("Redis unavailable")

    monkeypatch.setattr(RateLimitService, "check", failing_check)

    response = await authenticated_test_client.get(
        "/api/v1/auth/sessions"
    )

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.json()["detail"] == (
        "Rate limiting service temporarily unavailable"
    )
    assert response.headers["Retry-After"] == "5"
