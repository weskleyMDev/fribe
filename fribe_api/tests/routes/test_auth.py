import asyncio
import uuid

from fastapi import status
from httpx import AsyncClient
import pytest
from sqlalchemy import select

from fribe_api.v1.core.constants import MAX_SESSION, TEST_SESSIONS_REJECTED
from fribe_api.v1.core.secutiry import decode_access_token, hash_password
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.user import User
from tests.services.test_sale_create import MIN_LENGTH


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
