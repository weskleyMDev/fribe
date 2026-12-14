import asyncio
from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from fribe_api.v1.core.exceptions.sale import (
    SaleAlreadyCancelledError,
    SaleNotFoundError,
)
from fribe_api.v1.enums.product import UnitOfMeasure
from fribe_api.v1.enums.sale import DiscountType, SaleStatus
from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.product import Product
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.stock_movement import StockMovement
from fribe_api.v1.schemas.product import ProductCreate
from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse
from fribe_api.v1.schemas.sale_item import SaleItemCreate
from fribe_api.v1.schemas.stock_movement import StockMovementCreate
from fribe_api.v1.services.product import ProductService
from fribe_api.v1.services.sale import SaleService
from fribe_api.v1.services.stock_movement import StockMovementService


async def _create_sale_with_stock(
    session_factory: async_sessionmaker[AsyncSession],
    user_id: int,
    category_id: int,
    customer_id: int,
    quantity: Decimal = Decimal("2.000"),
) -> int:

    async with UnitOfWork(session_factory) as uow:
        product_service = ProductService(uow.session, user_id)

        product = await product_service.create(
            ProductCreate(
                name="Produto Cancelamento",
                description="Produto para testes de cancelamento",
                price=Decimal("15.00"),
                cost_price=Decimal("8.00"),
                minimum_quantity=Decimal("1.000"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=category_id,
            )
        )

        movement_service = StockMovementService(
            uow.session,
            user_id,
        )

        await movement_service.create(
            StockMovementCreate(
                product_id=product.id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("5.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            )
        )

        service = SaleService(uow.session, user_id)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product.id,
                        quantity=quantity,
                    )
                ],
                discount_type=DiscountType.NONE,
                payments=[],
            )
        )

        return sale.id, product.id


@pytest.mark.asyncio
async def test_cancel_sale_restores_stock(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    sale_id, product_id = await _create_sale_with_stock(
        concurrency_session_factory,
        concurrency_user_id,
        concurrency_category_id,
        concurrency_customer_id,
    )

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)
        assert product.quantity == Decimal("3.000")

    async with concurrency_session_factory() as session, session.begin():
        service = SaleService(session, concurrency_user_id)
        sale = await service.cancel(sale_id)

        assert sale.status == SaleStatus.CANCELLED.value
        assert sale.cancelled_at is not None

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)

        assert product.quantity == Decimal("5.000")


@pytest.mark.asyncio
async def test_cancel_sale_creates_stock_movements(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    sale_id, product_id = await _create_sale_with_stock(
        concurrency_session_factory,
        concurrency_user_id,
        concurrency_category_id,
        concurrency_customer_id,
    )

    async with concurrency_session_factory() as session, session.begin():
        service = SaleService(session, concurrency_user_id)
        await service.cancel(sale_id)

    async with concurrency_session_factory() as session:
        result = await session.execute(
            select(StockMovement).where(
                StockMovement.sale_id == sale_id,
                StockMovement.product_id == product_id,
                StockMovement.reason == MovementReason.SALE_CANCELLATION.value,
            )
        )

        movements = result.scalars().all()

        assert len(movements) == 1

        movement = movements[0]

        assert movement.movement_type == MovementType.ENTRY.value
        assert movement.quantity == Decimal("2.000")
        assert movement.sale_id == sale_id


@pytest.mark.asyncio
async def test_cancel_already_cancelled_sale(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    sale_id, product_id = await _create_sale_with_stock(
        concurrency_session_factory,
        concurrency_user_id,
        concurrency_category_id,
        concurrency_customer_id,
    )

    async with concurrency_session_factory() as session, session.begin():
        service = SaleService(session, concurrency_user_id)
        await service.cancel(sale_id)

    with pytest.raises(SaleAlreadyCancelledError):
        async with concurrency_session_factory() as session:  # noqa: SIM117
            async with session.begin():
                service = SaleService(session, concurrency_user_id)
                await service.cancel(sale_id)

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)

        assert product.quantity == Decimal("5.000")

        movements_count = await session.scalar(
            select(func.count(StockMovement.id)).where(
                StockMovement.sale_id == sale_id,
                StockMovement.reason == MovementReason.SALE_CANCELLATION.value,
            )
        )

        assert movements_count == 1


@pytest.mark.asyncio
async def test_cancel_nonexistent_sale(
    concurrency_session_factory,
    concurrency_user_id,
):
    with pytest.raises(SaleNotFoundError):
        async with concurrency_session_factory() as session:  # noqa: SIM117
            async with session.begin():
                service = SaleService(session, concurrency_user_id)
                await service.cancel(999999999)


@pytest.mark.asyncio
async def test_concurrent_cancellation_does_not_duplicate_stock(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    sale_id, product_id = await _create_sale_with_stock(
        concurrency_session_factory,
        concurrency_user_id,
        concurrency_category_id,
        concurrency_customer_id,
    )

    async def execute_cancellation():
        async with concurrency_session_factory() as session:  # noqa: SIM117
            async with session.begin():
                service = SaleService(session, concurrency_user_id)
                return await service.cancel(sale_id)

    results = await asyncio.gather(
        execute_cancellation(),
        execute_cancellation(),
        return_exceptions=True,
    )

    successful = [
        result for result in results if isinstance(result, SaleResponse)
    ]

    failed = [
        result
        for result in results
        if isinstance(result, SaleAlreadyCancelledError)
    ]

    assert len(successful) == 1
    assert len(failed) == 1

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)

        assert product.quantity == Decimal("5.000")

        movements_count = await session.scalar(
            select(func.count(StockMovement.id)).where(
                StockMovement.sale_id == sale_id,
                StockMovement.reason == MovementReason.SALE_CANCELLATION.value,
            )
        )

        assert movements_count == 1

        sale = await session.get(Sale, sale_id)

        assert sale.status == SaleStatus.CANCELLED.value
