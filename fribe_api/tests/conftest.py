import uuid

from httpx import ASGITransport, AsyncClient
import pytest
import pytest_asyncio
from redis.asyncio import Redis, from_url
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from testcontainers.core.container import DockerContainer
from testcontainers.postgres import PostgresContainer

from fribe_api.v1.core.secutiry import hash_password
from fribe_api.v1.database.dependencies import Base, get_uow
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.main import app
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.user import User

# async def _create_committed_test_user(
#     session_factory: async_sessionmaker[AsyncSession],
#     role_type: RoleType,
# ) -> int:
#     async with session_factory() as session:
#         result = await session.execute(
#             select(Role).where(Role.name == role_type.value)
#         )
#         role = result.scalar_one_or_none()

#         if role is None:
#             role = Role(
#                 name=role_type.value,
#                 description=(
#                     "Administrador"
#                     if role_type == RoleType.ADMIN
#                     else "Usuário comum"
#                 ),
#             )
#             session.add(role)
#             await session.flush()

#         user = User(
#             name="Usuário Teste",
#             email=f"teste-{uuid.uuid4().hex}@example.com",
#             password=hash_password("TestPassword123"),
#             role_id=role.id,
#         )

#         session.add(user)
#         await session.flush()

#         user_id = user.id

#         await session.commit()

#         return user_id


# @pytest_asyncio.fixture
# async def concurrency_session_factory():
#     engine = create_async_engine(
#         # settings.TEST_DATABASE_URL,
#         echo=False,
#     )

#     try:
#         yield async_sessionmaker(
#             bind=engine,
#             class_=AsyncSession,
#             autoflush=False,
#             expire_on_commit=False,
#         )
#     finally:
#         await engine.dispose()


# @pytest_asyncio.fixture
# async def concurrency_user_id(concurrency_session_factory):
#     return await _create_committed_test_user(
#         concurrency_session_factory,
#         RoleType.USER,
#     )


# @pytest_asyncio.fixture
# async def concurrency_category_id(concurrency_session_factory):
#     async with concurrency_session_factory() as session:
#         service = CategoryService(session)

#         category = await service.create(
#             CategoryCreate(name=f"Categoria {uuid.uuid4().hex[:8]}")
#         )

#         category_id = category.id

#         await session.commit()

#         return category_id


# @pytest_asyncio.fixture
# async def concurrency_customer_id(concurrency_session_factory):
#     async with concurrency_session_factory() as session:
#         service = CustomerService(session)

#         customer = await service.create(
#             CustomerCreate(name="Cliente Concorrência")
#         )

#         customer_id = customer.id

#         await session.commit()

#         return customer_id


# async def _create_test_user(
#     session_factory: async_sessionmaker[AsyncSession],
#     role_type: RoleType,
# ) -> int:
#     async with UnitOfWork(session_factory) as uow:
#         result = await uow.session.execute(
#             select(Role).where(Role.name == role_type.value)
#         )
#         role = result.scalar_one_or_none()

#         if role is None:
#             role = Role(
#                 name=role_type.value,
#                 description=(
#                     "Administrador"
#                     if role_type == RoleType.ADMIN
#                     else "Usuário comum"
#                 ),
#             )
#             uow.session.add(role)
#             await uow.session.flush()

#         user = User(
#             name=(
#                 "Administrador Teste"
#                 if role_type == RoleType.ADMIN
#                 else "Usuário Teste"
#             ),
#             email=f"teste-{uuid.uuid4().hex}@example.com",
#             password=hash_password("TestPassword123"),
#             role_id=role.id,
#         )

#         uow.session.add(user)
#         await uow.session.flush()

#         return user.id


# @pytest_asyncio.fixture
# async def test_connection():
#     test_engine = create_async_engine(
#         # settings.TEST_DATABASE_URL,
#         echo=False,
#     )

#     async with test_engine.connect() as connection:
#         transaction = await connection.begin()

#         try:
#             yield connection
#         finally:
#             if transaction.is_active:
#                 await transaction.rollback()

#     await test_engine.dispose()


# @pytest_asyncio.fixture
# async def test_session_factory(test_connection: AsyncConnection):
#     return async_sessionmaker(
#         bind=test_connection,
#         class_=AsyncSession,
#         autoflush=False,
#         expire_on_commit=False,
#         join_transaction_mode="create_savepoint",
#     )


# @pytest_asyncio.fixture
# async def test_session(test_session_factory: async_sessionmaker[AsyncSession]):
#     async with test_session_factory() as session:
#         yield session


# @pytest_asyncio.fixture
# async def category_id(
#     test_session_factory: async_sessionmaker[AsyncSession],
# ) -> int:
#     async with UnitOfWork(test_session_factory) as uow:
#         service = CategoryService(uow.session)
#         category = await service.create(CategoryCreate(name="Categoria Teste"))
#         return category.id


# @pytest_asyncio.fixture
# async def second_category_id(
#     test_session_factory: async_sessionmaker[AsyncSession],
# ):
#     async with UnitOfWork(test_session_factory) as uow:
#         service = CategoryService(uow.session)
#         category = await service.create(CategoryCreate(name="Outra Categoria"))
#         return category.id


# @pytest_asyncio.fixture
# async def test_user_id(
#     test_session_factory: async_sessionmaker[AsyncSession],
# ):
#     return await _create_test_user(
#         test_session_factory,
#         RoleType.USER,
#     )


# @pytest_asyncio.fixture
# async def test_admin_id(
#     test_session_factory: async_sessionmaker[AsyncSession],
# ):
#     return await _create_test_user(
#         test_session_factory,
#         RoleType.ADMIN,
#     )


# @pytest.fixture
# def product_data(category_id: int):
#     return ProductCreate(
#         name="Produto Teste",
#         description="Descrição do produto",
#         price=Decimal("15.00"),
#         cost_price=Decimal("8.00"),
#         minimum_quantity=Decimal("2.000"),
#         unit_of_measure=UnitOfMeasure.UNIT,
#         category_id=category_id,
#     )


# @pytest.fixture
# def product_kg_data(category_id: int):
#     return ProductCreate(
#         name="Produto em Quilogramas",
#         description="Produto com quantidade fracionada",
#         price=Decimal("15.00"),
#         cost_price=Decimal("8.00"),
#         minimum_quantity=Decimal("2.000"),
#         unit_of_measure=UnitOfMeasure.KG,
#         category_id=category_id,
#     )


# @pytest_asyncio.fixture
# async def customer_id(
#     test_session_factory: async_sessionmaker[AsyncSession],
# ) -> int:
#     async with UnitOfWork(test_session_factory) as uow:
#         service = CustomerService(uow.session)

#         customer = await service.create(
#             CustomerCreate(
#                 name="Cliente Teste",
#             )
#         )

#         return customer.id


# @pytest_asyncio.fixture
# async def second_customer_id(
#     test_session_factory: async_sessionmaker[AsyncSession],
# ) -> int:
#     async with UnitOfWork(test_session_factory) as uow:
#         service = CustomerService(uow.session)

#         customer = await service.create(
#             CustomerCreate(
#                 name="Cliente Teste 2",
#             )
#         )

#         return customer.id


@pytest.fixture(scope="session")
def test_infrastructure():
    with (
        PostgresContainer("postgres:18") as postgres,
        DockerContainer("redis:7-alpine")
        .with_exposed_ports(6379) as redis_container,
    ):
        postgres_url = postgres.get_connection_url(
            driver="asyncpg"
        )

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

    app.dependency_overrides[get_uow] = override_get_uow
    app.state.redis = test_redis

    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            yield client

    finally:
        app.dependency_overrides.clear()

        if hasattr(app.state, "redis"):
            del app.state.redis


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
