import uuid

from fastapi import status
from httpx import ASGITransport, AsyncClient
import pytest
import pytest_asyncio
from redis.asyncio import Redis, from_url
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from testcontainers.core.container import DockerContainer
from testcontainers.postgres import PostgresContainer

from fribe_api.v1.core.rate_limits.auth import login_rate_limit
from fribe_api.v1.core.secutiry import hash_password
from fribe_api.v1.database.dependencies import Base, get_uow
from fribe_api.v1.database.settings import settings
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.main import app
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.user import User


@pytest.fixture(scope="session")
def test_infrastructure():
    with (
        PostgresContainer("postgres:18") as postgres,
        DockerContainer("redis:7-alpine").with_exposed_ports(
            6379
        ) as redis_container,
    ):
        postgres_url = postgres.get_connection_url(driver="asyncpg")

        redis_url = (
            f"redis://{redis_container.get_container_host_ip()}:"
            f"{redis_container.get_exposed_port(6379)}/0"
        )

        yield {
            "postgres_url": postgres_url,
            "redis_url": redis_url,
        }


@pytest_asyncio.fixture
async def test_engine(test_infrastructure):
    engine = create_async_engine(
        test_infrastructure["postgres_url"],
        echo=False,
    )

    try:
        async with engine.begin() as connection:
            await connection.execute(
                text("CREATE EXTENSION IF NOT EXISTS pg_trgm")
            )
            await connection.run_sync(Base.metadata.create_all)

        yield engine

        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)

    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def concurrency_session_factory(test_engine):
    return async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest_asyncio.fixture
async def test_connection(test_engine):
    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        try:
            yield connection
        finally:
            if transaction.is_active:
                await transaction.rollback()


@pytest_asyncio.fixture
async def test_session_factory(test_connection: AsyncConnection):
    return async_sessionmaker(
        bind=test_connection,
        class_=AsyncSession,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )


@pytest_asyncio.fixture
async def test_redis(test_infrastructure):
    client: Redis = from_url(
        test_infrastructure["redis_url"],
        encoding="utf-8",
        decode_responses=True,
    )

    try:
        await client.ping()
        await client.flushdb()

        yield client

    finally:
        await client.flushdb()
        await client.aclose()


@pytest_asyncio.fixture
async def test_client(test_session_factory, test_redis):
    async def override_get_uow():
        async with UnitOfWork(test_session_factory) as uow:
            yield uow

    app.dependency_overrides[get_uow] = override_get_uow
    app.state.redis = test_redis

    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={
                "Origin": settings.FRONTEND_ORIGIN,
            },
        ) as client:
            yield client

    finally:
        app.dependency_overrides.clear()
        if hasattr(app.state, "redis"):
            del app.state.redis


@pytest_asyncio.fixture
async def concurrency_test_client(
    concurrency_session_factory,
    test_redis,
):
    async def override_get_uow():
        async with UnitOfWork(concurrency_session_factory) as uow:
            yield uow

    async def disable_rate_limit():
        pass

    app.dependency_overrides[get_uow] = override_get_uow
    app.dependency_overrides[login_rate_limit] = disable_rate_limit

    app.state.redis = test_redis
    app.state.disable_rate_limit = True

    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={
                "Origin": settings.FRONTEND_ORIGIN,
            },
        ) as client:
            yield client

    finally:
        app.dependency_overrides.clear()

        if hasattr(app.state, "redis"):
            del app.state.redis

        if hasattr(app.state, "disable_rate_limit"):
            del app.state.disable_rate_limit


@pytest_asyncio.fixture
async def auth_test_user(
    test_session_factory: async_sessionmaker[AsyncSession],
):
    email = f"auth-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123"

    async with UnitOfWork(test_session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == RoleType.USER.value)
        )
        role = result.scalar_one_or_none()

        if role is None:
            role = Role(
                name=RoleType.USER.value,
                description="Usuário comum",
            )
            uow.session.add(role)
            await uow.session.flush()

        user = User(
            name="Usuário Teste Auth",
            email=email,
            password=hash_password(password),
            role_id=role.id,
        )

        uow.session.add(user)
        await uow.session.flush()

        user_id = user.id

    return {
        "id": user_id,
        "email": email,
        "password": password,
    }


@pytest_asyncio.fixture
async def concurrency_auth_test_user(
    concurrency_session_factory: async_sessionmaker[AsyncSession],
):
    email = f"auth-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123"

    async with UnitOfWork(concurrency_session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == RoleType.USER.value)
        )

        role = result.scalar_one_or_none()

        if role is None:
            role = Role(
                name=RoleType.USER.value,
                description="Usuário comum",
            )
            uow.session.add(role)
            await uow.session.flush()

        user = User(
            name="Usuário Teste Auth",
            email=email,
            password=hash_password(password),
            role_id=role.id,
        )

        uow.session.add(user)
        await uow.session.flush()

        user_id = user.id

    return {
        "id": user_id,
        "email": email,
        "password": password,
    }


@pytest_asyncio.fixture
async def authenticated_test_client(
    test_client: AsyncClient,
    auth_test_user: dict,
):
    response = await test_client.post(
        "/api/v1/auth/login",
        json={
            "email": auth_test_user["email"],
            "password": auth_test_user["password"],
        },
    )

    assert response.status_code == status.HTTP_200_OK

    csrf_token = response.json()["csrf_token"]

    assert csrf_token

    assert settings.SESSION_COOKIE_NAME in (test_client.cookies)

    test_client.headers.update(
        {
            "Origin": settings.FRONTEND_ORIGIN,
            "X-CSRF-Token": csrf_token,
        }
    )

    yield test_client


@pytest_asyncio.fixture
async def second_auth_test_user(
    test_session_factory: async_sessionmaker[AsyncSession],
):
    email = f"auth-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123"

    async with UnitOfWork(test_session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == RoleType.USER.value)
        )
        role = result.scalar_one()

        user = User(
            name="Segundo Usuário Teste",
            email=email,
            password=hash_password(password),
            role_id=role.id,
        )

        uow.session.add(user)
        await uow.session.flush()

        user_id = user.id

    return {
        "id": user_id,
        "email": email,
        "password": password,
    }
