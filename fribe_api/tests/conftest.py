import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from fribe_api.database.settings import settings


@pytest_asyncio.fixture
async def test_connection():
    test_engine = create_async_engine(
        settings.TEST_DATABASE_URL,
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
async def test_session_factory(test_connection):
    return async_sessionmaker(
        bind=test_connection,
        class_=AsyncSession,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )
