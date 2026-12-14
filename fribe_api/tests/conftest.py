from decimal import Decimal
import uuid

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from fribe_api.v1.core.secutiry import hash_password
from fribe_api.v1.database.settings import settings
from fribe_api.v1.enums.product import UnitOfMeasure
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.user import User
from fribe_api.v1.schemas.category import CategoryCreate
from fribe_api.v1.schemas.customer import CustomerCreate
from fribe_api.v1.schemas.product import ProductCreate
from fribe_api.v1.services.category import CategoryService
from fribe_api.v1.services.customer import CustomerService


async def _create_committed_test_user(
    session_factory: async_sessionmaker[AsyncSession],
    role_type: RoleType,
) -> int:
    async with session_factory() as session:
        result = await session.execute(
            select(Role).where(Role.name == role_type.value)
        )
        role = result.scalar_one_or_none()

        if role is None:
            role = Role(
                name=role_type.value,
                description=(
                    "Administrador"
                    if role_type == RoleType.ADMIN
                    else "Usuário comum"
                ),
            )
            session.add(role)
            await session.flush()

        user = User(
            name="Usuário Teste",
            email=f"teste-{uuid.uuid4().hex}@example.com",
            password=hash_password("TestPassword123"),
            role_id=role.id,
        )

        session.add(user)
        await session.flush()

        user_id = user.id

        await session.commit()

        return user_id


@pytest_asyncio.fixture
async def concurrency_session_factory():
    engine = create_async_engine(
        # settings.TEST_DATABASE_URL,
        echo=False,
    )

    try:
        yield async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            autoflush=False,
            expire_on_commit=False,
        )
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def concurrency_user_id(concurrency_session_factory):
    return await _create_committed_test_user(
        concurrency_session_factory,
        RoleType.USER,
    )


@pytest_asyncio.fixture
async def concurrency_category_id(concurrency_session_factory):
    async with concurrency_session_factory() as session:
        service = CategoryService(session)

        category = await service.create(
            CategoryCreate(name=f"Categoria {uuid.uuid4().hex[:8]}")
        )

        category_id = category.id

        await session.commit()

        return category_id


@pytest_asyncio.fixture
async def concurrency_customer_id(concurrency_session_factory):
    async with concurrency_session_factory() as session:
        service = CustomerService(session)

        customer = await service.create(
            CustomerCreate(name="Cliente Concorrência")
        )

        customer_id = customer.id

        await session.commit()

        return customer_id


async def _create_test_user(
    session_factory: async_sessionmaker[AsyncSession],
    role_type: RoleType,
) -> int:
    async with UnitOfWork(session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == role_type.value)
        )
        role = result.scalar_one_or_none()

        if role is None:
            role = Role(
                name=role_type.value,
                description=(
                    "Administrador"
                    if role_type == RoleType.ADMIN
                    else "Usuário comum"
                ),
            )
            uow.session.add(role)
            await uow.session.flush()

        user = User(
            name=(
                "Administrador Teste"
                if role_type == RoleType.ADMIN
                else "Usuário Teste"
            ),
            email=f"teste-{uuid.uuid4().hex}@example.com",
            password=hash_password("TestPassword123"),
            role_id=role.id,
        )

        uow.session.add(user)
        await uow.session.flush()

        return user.id


@pytest_asyncio.fixture
async def test_connection():
    test_engine = create_async_engine(
        # settings.TEST_DATABASE_URL,
        echo=False,
    )

    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        try:
            yield connection
        finally:
            if transaction.is_active:
                await transaction.rollback()

    await test_engine.dispose()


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
async def test_session(test_session_factory: async_sessionmaker[AsyncSession]):
    async with test_session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def category_id(
    test_session_factory: async_sessionmaker[AsyncSession],
) -> int:
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)
        category = await service.create(CategoryCreate(name="Categoria Teste"))
        return category.id


@pytest_asyncio.fixture
async def second_category_id(
    test_session_factory: async_sessionmaker[AsyncSession],
):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)
        category = await service.create(CategoryCreate(name="Outra Categoria"))
        return category.id


@pytest_asyncio.fixture
async def test_user_id(
    test_session_factory: async_sessionmaker[AsyncSession],
):
    return await _create_test_user(
        test_session_factory,
        RoleType.USER,
    )


@pytest_asyncio.fixture
async def test_admin_id(
    test_session_factory: async_sessionmaker[AsyncSession],
):
    return await _create_test_user(
        test_session_factory,
        RoleType.ADMIN,
    )


@pytest.fixture
def product_data(category_id: int):
    return ProductCreate(
        name="Produto Teste",
        description="Descrição do produto",
        price=Decimal("15.00"),
        cost_price=Decimal("8.00"),
        minimum_quantity=Decimal("2.000"),
        unit_of_measure=UnitOfMeasure.UNIT,
        category_id=category_id,
    )


@pytest.fixture
def product_kg_data(category_id: int):
    return ProductCreate(
        name="Produto em Quilogramas",
        description="Produto com quantidade fracionada",
        price=Decimal("15.00"),
        cost_price=Decimal("8.00"),
        minimum_quantity=Decimal("2.000"),
        unit_of_measure=UnitOfMeasure.KG,
        category_id=category_id,
    )


@pytest_asyncio.fixture
async def customer_id(
    test_session_factory: async_sessionmaker[AsyncSession],
) -> int:
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customer = await service.create(
            CustomerCreate(
                name="Cliente Teste",
            )
        )

        return customer.id


@pytest_asyncio.fixture
async def second_customer_id(
    test_session_factory: async_sessionmaker[AsyncSession],
) -> int:
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customer = await service.create(
            CustomerCreate(
                name="Cliente Teste 2",
            )
        )

        return customer.id
