import asyncio
from datetime import UTC, datetime, timedelta
import json
import uuid

import pytest
from redis.asyncio import Redis

from fribe_api.v1.core.constants import (
    MAX_SESSION,
    MAX_TEST_TTL,
    TEST_SESSIONS_REJECTED,
)
from fribe_api.v1.services.session import (
    SessionLimitExceededError,
    SessionService,
)
from tests.services.test_sale_create import MIN_LENGTH


@pytest.mark.asyncio
async def test_create_session(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=900,
    )

    session_data = await test_redis.get(f"session:{jti}")

    assert session_data is not None

    session = json.loads(session_data)

    assert session["user_id"] == user_id
    assert session["jti"] == jti
    assert "created_at" in session
    assert "expires_at" in session

    sessions_index = await test_redis.smembers(f"user_sessions:{user_id}")

    assert jti in sessions_index


@pytest.mark.asyncio
async def test_is_session_active(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=900,
    )

    assert await service.is_session_active(user_id, jti) is True


@pytest.mark.asyncio
async def test_session_belongs_to_user(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    another_user_id = 2
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=900,
    )

    assert await service.is_session_active(user_id, jti) is True

    assert (
        await service.is_session_active(
            another_user_id,
            jti,
        )
        is False
    )


@pytest.mark.asyncio
async def test_session_ttl(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=900,
    )

    ttl = await test_redis.ttl(f"session:{jti}")

    assert 0 < ttl <= MAX_TEST_TTL


@pytest.mark.asyncio
async def test_revoke_session(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=900,
    )

    result = await service.revoke_session(
        user_id=user_id,
        jti=jti,
    )

    assert result is True

    session_data = await test_redis.get(f"session:{jti}")

    assert session_data is None

    sessions_index = await test_redis.smembers(f"user_sessions:{user_id}")

    assert jti not in sessions_index

    assert await service.is_session_active(user_id, jti) is False


@pytest.mark.asyncio
async def test_cannot_revoke_another_users_session(test_redis: Redis):
    service = SessionService(test_redis)

    owner_id = 1
    another_user_id = 2
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=owner_id,
        jti=jti,
        expires_in=900,
    )

    result = await service.revoke_session(
        user_id=another_user_id,
        jti=jti,
    )

    assert result is False

    assert await service.is_session_active(owner_id, jti) is True


@pytest.mark.asyncio
async def test_revoke_all_sessions(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    another_user_id = 2

    user_jtis = [str(uuid.uuid4()) for _ in range(3)]
    another_user_jti = str(uuid.uuid4())

    for jti in user_jtis:
        await service.create_session(
            user_id=user_id,
            jti=jti,
            expires_in=900,
        )

    await service.create_session(
        user_id=another_user_id,
        jti=another_user_jti,
        expires_in=900,
    )

    revoked_count = await service.revoke_all_sessions(user_id)

    assert revoked_count == MAX_SESSION

    for jti in user_jtis:
        assert await test_redis.exists(f"session:{jti}") == 0

    assert await test_redis.exists(f"session:{another_user_jti}") == 1

    assert await test_redis.exists(f"user_sessions:{user_id}") == 0

    assert (
        await service.is_session_active(
            another_user_id,
            another_user_jti,
        )
        is True
    )


@pytest.mark.asyncio
async def test_list_active_sessions(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    another_user_id = 2

    user_jtis = [str(uuid.uuid4()) for _ in range(2)]
    another_user_jti = str(uuid.uuid4())

    for jti in user_jtis:
        await service.create_session(
            user_id=user_id,
            jti=jti,
            expires_in=900,
        )

    await service.create_session(
        user_id=another_user_id,
        jti=another_user_jti,
        expires_in=900,
    )

    sessions = await service.list_active_sessions(user_id)

    assert len(sessions) == MIN_LENGTH

    returned_jtis = {session["jti"] for session in sessions}

    assert returned_jtis == set(user_jtis)

    for session in sessions:
        assert session["user_id"] == user_id
        assert "created_at" in session
        assert "expires_at" in session

    assert another_user_jti not in returned_jtis


@pytest.mark.asyncio
async def test_list_sessions_removes_expired_sessions(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 1
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=1,
    )

    # Confirma que a sessão foi registrada no índice.
    assert await test_redis.sismember(
        f"user_sessions:{user_id}",
        jti,
    )

    # Aguarda a expiração automática pelo Redis.
    await asyncio.sleep(1.2)

    sessions = await service.list_active_sessions(user_id)

    assert sessions == []

    # Confirma que a referência obsoleta foi removida.
    assert not await test_redis.sismember(
        f"user_sessions:{user_id}",
        jti,
    )

    assert await test_redis.exists(f"session:{jti}") == 0


@pytest.mark.asyncio
async def test_create_session_removes_expired_index_entries(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 1
    expired_jti = str(uuid.uuid4())
    new_jti = str(uuid.uuid4())

    # Cria uma sessão com validade curta.
    await service.create_session(
        user_id=user_id,
        jti=expired_jti,
        expires_in=1,
    )

    # Aguarda a expiração da chave individual.
    await asyncio.sleep(1.2)

    # Confirma que o índice ainda contém a referência antiga.
    assert await test_redis.sismember(
        f"user_sessions:{user_id}",
        expired_jti,
    )

    # Cria uma nova sessão.
    await service.create_session(
        user_id=user_id,
        jti=new_jti,
        expires_in=900,
    )

    # A referência antiga deve ter sido removida.
    assert not await test_redis.sismember(
        f"user_sessions:{user_id}",
        expired_jti,
    )

    # A nova sessão deve estar registrada.
    assert await test_redis.sismember(
        f"user_sessions:{user_id}",
        new_jti,
    )

    # O índice deve conter somente a nova sessão.
    sessions = await test_redis.smembers(f"user_sessions:{user_id}")

    assert sessions == {new_jti}


@pytest.mark.asyncio
async def test_maximum_three_simultaneous_sessions(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 1
    jtis = [str(uuid.uuid4()) for _ in range(3)]

    for jti in jtis:
        await service.create_session(
            user_id=user_id,
            jti=jti,
            expires_in=900,
        )

    sessions = await service.list_active_sessions(user_id)

    assert len(sessions) == MAX_SESSION


@pytest.mark.asyncio
async def test_fourth_session_is_rejected(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1

    for _ in range(3):
        await service.create_session(
            user_id=user_id,
            jti=str(uuid.uuid4()),
            expires_in=900,
        )

    with pytest.raises(SessionLimitExceededError):
        await service.create_session(
            user_id=user_id,
            jti=str(uuid.uuid4()),
            expires_in=900,
        )

    sessions = await service.list_active_sessions(user_id)

    assert len(sessions) == MAX_SESSION


@pytest.mark.asyncio
async def test_concurrent_session_limit(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    attempts = 10

    async def create_session():
        jti = str(uuid.uuid4())

        try:
            await service.create_session(
                user_id=user_id,
                jti=jti,
                expires_in=900,
            )
            return True

        except SessionLimitExceededError:
            return False

    results = await asyncio.gather(
        *(create_session() for _ in range(attempts))
    )

    successful = results.count(True)
    rejected = results.count(False)

    sessions = await service.list_active_sessions(user_id)

    assert successful == MAX_SESSION
    assert rejected == TEST_SESSIONS_REJECTED
    assert len(sessions) == MAX_SESSION

    sessions_index = await test_redis.smembers(f"user_sessions:{user_id}")

    assert len(sessions_index) == MAX_SESSION


@pytest.mark.asyncio
async def test_revoke_nonexistent_session(test_redis: Redis):
    service = SessionService(test_redis)

    user_id = 1
    jti = str(uuid.uuid4())

    result = await service.revoke_session(user_id, jti)

    assert result is False

    assert await test_redis.exists(f"session:{jti}") == 0

    assert await test_redis.exists(f"user_sessions:{user_id}") == 0


@pytest.mark.asyncio
async def test_revoke_all_without_sessions(test_redis: Redis):
    service = SessionService(test_redis)

    result = await service.revoke_all_sessions(user_id=1)

    assert result == 0

    assert await test_redis.exists("user_sessions:1") == 0


@pytest.mark.asyncio
async def test_concurrent_session_creation_respects_limit(
    test_redis: Redis,
):
    service = SessionService(test_redis)
    user_id = 100

    async def create_session():
        jti = str(uuid.uuid4())

        try:
            await service.create_session(
                user_id=user_id,
                jti=jti,
                expires_in=3600,
            )
            return True
        except SessionLimitExceededError:
            return False

    results = await asyncio.gather(*(create_session() for _ in range(10)))

    assert sum(results) == SessionService.MAX_SESSIONS

    sessions = await service.list_active_sessions(user_id)

    assert len(sessions) == SessionService.MAX_SESSIONS

    assert (
        await test_redis.scard(f"user_sessions:{user_id}")
        == SessionService.MAX_SESSIONS
    )


@pytest.mark.asyncio
async def test_concurrent_sessions_are_isolated_by_user(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_ids = [101, 102]

    async def create_sessions(user_id: int):
        async def create():
            jti = str(uuid.uuid4())

            try:
                await service.create_session(
                    user_id=user_id,
                    jti=jti,
                    expires_in=3600,
                )
                return True
            except SessionLimitExceededError:
                return False

        return await asyncio.gather(*(create() for _ in range(10)))

    results = await asyncio.gather(
        *(create_sessions(user_id) for user_id in user_ids)
    )

    for user_id, user_results in zip(user_ids, results, strict=False):
        assert sum(user_results) == SessionService.MAX_SESSIONS

        sessions = await service.list_active_sessions(user_id)

        assert len(sessions) == SessionService.MAX_SESSIONS


@pytest.mark.asyncio
async def test_concurrent_revoke_same_session(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 200
    jti = str(uuid.uuid4())

    await service.create_session(
        user_id=user_id,
        jti=jti,
        expires_in=3600,
    )

    results = await asyncio.gather(
        *(service.revoke_session(user_id, jti) for _ in range(10))
    )

    assert sum(results) == 1

    assert not await service.is_session_active(user_id, jti)

    assert not await test_redis.sismember(
        f"user_sessions:{user_id}",
        jti,
    )


@pytest.mark.asyncio
async def test_concurrent_revoke_all_sessions(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 201

    jtis = [str(uuid.uuid4()) for _ in range(3)]

    for jti in jtis:
        await service.create_session(
            user_id=user_id,
            jti=jti,
            expires_in=3600,
        )

    results = await asyncio.gather(
        *(service.revoke_all_sessions(user_id) for _ in range(5))
    )

    assert sum(results) == MAX_SESSION

    assert await service.list_active_sessions(user_id) == []

    assert await test_redis.exists(f"user_sessions:{user_id}") == 0

    for jti in jtis:
        assert await test_redis.exists(f"session:{jti}") == 0


@pytest.mark.asyncio
async def test_list_active_sessions_ignores_invalid_json(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 300
    jti = str(uuid.uuid4())

    await test_redis.sadd(f"user_sessions:{user_id}", jti)
    await test_redis.set(f"session:{jti}", "{invalid-json")

    sessions = await service.list_active_sessions(user_id)

    assert sessions == []

    assert await test_redis.exists(f"session:{jti}") == 1

    assert (
        await test_redis.sismember(
            f"user_sessions:{user_id}",
            jti,
        )
        == 0
    )


@pytest.mark.asyncio
async def test_list_active_sessions_rejects_foreign_user(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 301
    foreign_user_id = 302
    jti = str(uuid.uuid4())

    session_data = {
        "user_id": foreign_user_id,
        "jti": jti,
        "created_at": datetime.now(UTC).isoformat(),
        "expires_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat(),
    }

    await test_redis.set(
        f"session:{jti}",
        json.dumps(session_data),
        ex=3600,
    )

    await test_redis.sadd(
        f"user_sessions:{user_id}",
        jti,
    )

    sessions = await service.list_active_sessions(user_id)

    assert sessions == []

    assert await test_redis.exists(f"session:{jti}") == 1

    assert (
        await test_redis.sismember(
            f"user_sessions:{user_id}",
            jti,
        )
        == 0
    )


@pytest.mark.asyncio
async def test_list_active_sessions_rejects_mismatched_jti(
    test_redis: Redis,
):
    service = SessionService(test_redis)

    user_id = 303
    indexed_jti = str(uuid.uuid4())
    stored_jti = str(uuid.uuid4())

    session_data = {
        "user_id": user_id,
        "jti": stored_jti,
        "created_at": datetime.now(UTC).isoformat(),
        "expires_at": (datetime.now(UTC) + timedelta(hours=1)).isoformat(),
    }

    await test_redis.set(
        f"session:{indexed_jti}",
        json.dumps(session_data),
        ex=3600,
    )

    await test_redis.sadd(
        f"user_sessions:{user_id}",
        indexed_jti,
    )

    sessions = await service.list_active_sessions(user_id)

    assert sessions == []

    assert await test_redis.exists(f"session:{indexed_jti}") == 1

    assert (
        await test_redis.sismember(
            f"user_sessions:{user_id}",
            indexed_jti,
        )
        == 0
    )
