import asyncio
from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from fribe_api.v1.core.exceptions.sale import InsufficientSaleStockError
from fribe_api.v1.enums.product import UnitOfMeasure
from fribe_api.v1.enums.sale import PaymentStatus, SaleStatus
from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.product import Product
from fribe_api.v1.models.sale import DiscountType, Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.stock_movement import StockMovement
from fribe_api.v1.schemas.product import ProductCreate
from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse
from fribe_api.v1.schemas.sale_item import SaleItemCreate
from fribe_api.v1.schemas.stock_movement import StockMovementCreate
from fribe_api.v1.services.product import ProductService
from fribe_api.v1.services.sale import SaleService
from fribe_api.v1.services.stock_movement import StockMovementService

MIN_LENGTH = 2


@pytest.mark.asyncio
async def test_concurrent_sales_cannot_oversell_stock(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_id = await _create_product_with_stock(
        concurrency_session_factory,
        concurrency_category_id,
        concurrency_user_id,
        Decimal("1.000"),
    )

    results = await asyncio.gather(
        _execute_concurrent_sale(
            concurrency_session_factory,
            concurrency_user_id,
            concurrency_customer_id,
            product_id,
        ),
        _execute_concurrent_sale(
            concurrency_session_factory,
            concurrency_user_id,
            concurrency_customer_id,
            product_id,
        ),
        return_exceptions=True,
    )

    successful_sales = [
        result for result in results if isinstance(result, SaleResponse)
    ]

    failed_sales = [
        result
        for result in results
        if isinstance(result, InsufficientSaleStockError)
    ]

    assert len(successful_sales) == 1
    assert len(failed_sales) == 1

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)

        assert product is not None
        assert product.quantity == Decimal("0.000")

        sales_count = await session.scalar(
            select(func.count(Sale.id)).where(
                Sale.items.any(SaleItem.product_id == product_id)
            )
        )

        assert sales_count == 1

        movements_count = await session.scalar(
            select(func.count(StockMovement.id)).where(
                StockMovement.product_id == product_id,
                StockMovement.reason == MovementReason.SALE.value,
            )
        )

        assert movements_count == 1


@pytest.mark.asyncio
async def test_concurrent_sales_with_different_products(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_ids = []

    for _ in range(2):
        product_id = await _create_product_with_stock(
            concurrency_session_factory,
            concurrency_category_id,
            concurrency_user_id,
            Decimal("1.000"),
        )
        product_ids.append(product_id)

    results = await asyncio.gather(
        *[
            _execute_concurrent_sale(
                concurrency_session_factory,
                concurrency_user_id,
                concurrency_customer_id,
                product_id,
            )
            for product_id in product_ids
        ],
        return_exceptions=True,
    )

    successful_sales = [
        result for result in results if isinstance(result, SaleResponse)
    ]

    assert len(successful_sales) == MIN_LENGTH

    async with concurrency_session_factory() as session:
        for product_id in product_ids:
            product = await session.get(Product, product_id)

            assert product is not None
            assert product.quantity == Decimal("0.000")


@pytest.mark.asyncio
async def test_failed_sale_does_not_create_stock_movement(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_id = await _create_product_with_stock(
        concurrency_session_factory,
        concurrency_category_id,
        concurrency_user_id,
        Decimal("1.000"),
    )

    with pytest.raises(InsufficientSaleStockError):
        async with concurrency_session_factory() as session:  # noqa: SIM117
            async with session.begin():
                service = SaleService(session, concurrency_user_id)

                await service.create(
                    SaleCreate(
                        customer_id=concurrency_customer_id,
                        items=[
                            SaleItemCreate(
                                product_id=product_id,
                                quantity=Decimal("2.000"),
                            )
                        ],
                        discount_type=DiscountType.NONE,
                        payments=[],
                    )
                )

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)

        assert product.quantity == Decimal("1.000")

        sales_count = await session.scalar(
            select(func.count(Sale.id))
            .join(SaleItem, SaleItem.sale_id == Sale.id)
            .where(SaleItem.product_id == product_id)
        )

        movements_count = await session.scalar(
            select(func.count(StockMovement.id)).where(
                StockMovement.product_id == product_id,
                StockMovement.reason == MovementReason.SALE.value,
            )
        )

        assert sales_count == 0
        assert movements_count == 0


@pytest.mark.asyncio
async def test_concurrent_sales_with_sufficient_stock(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_id = await _create_product_with_stock(
        concurrency_session_factory,
        concurrency_category_id,
        concurrency_user_id,
        Decimal("2.000"),
    )

    results = await asyncio.gather(
        _execute_concurrent_sale(
            concurrency_session_factory,
            concurrency_user_id,
            concurrency_customer_id,
            product_id,
        ),
        _execute_concurrent_sale(
            concurrency_session_factory,
            concurrency_user_id,
            concurrency_customer_id,
            product_id,
        ),
        return_exceptions=True,
    )

    successful_sales = [
        result for result in results if isinstance(result, SaleResponse)
    ]

    assert len(successful_sales) == MIN_LENGTH

    async with concurrency_session_factory() as session:
        product = await session.get(Product, product_id)

        assert product.quantity == Decimal("0.000")

    for sale in successful_sales:
        assert sale.status == SaleStatus.COMPLETED
        assert sale.payment_status == PaymentStatus.PENDING
        assert sale.paid_amount == Decimal("0.00")
        assert len(sale.items) == 1


async def _create_product_with_stock(
    session_factory: async_sessionmaker[AsyncSession],
    category_id: int,
    user_id: int,
    quantity: Decimal,
) -> int:
    async with UnitOfWork(session_factory) as uow:
        product_service = ProductService(uow.session, user_id)

        product = await product_service.create(
            ProductCreate(
                name="Produto Concorrência",
                description="Produto para teste de concorrência",
                price=Decimal("15.00"),
                cost_price=Decimal("8.00"),
                minimum_quantity=Decimal("2.000"),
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
                quantity=quantity,
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            )
        )

        return product.id


async def _execute_concurrent_sale(
    session_factory,
    user_id: int,
    customer_id: int,
    product_id: int,
):
    async with session_factory() as session, session.begin():
        service = SaleService(
            session=session,
            user_id=user_id,
        )

        return await service.create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("1.000"),
                    )
                ],
                discount_type=DiscountType.NONE,
                payments=[],
            )
        )
