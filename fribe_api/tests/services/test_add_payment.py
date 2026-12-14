import asyncio
from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from fribe_api.v1.core.exceptions.sale import PaymentExceedTotalError
from fribe_api.v1.enums.product import UnitOfMeasure
from fribe_api.v1.enums.sale import DiscountType, PaymentStatus
from fribe_api.v1.enums.sale_payment import PaymentMethod
from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.schemas.product import ProductCreate
from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse
from fribe_api.v1.schemas.sale_item import SaleItemCreate
from fribe_api.v1.schemas.sale_payment import SalePaymentCreate
from fribe_api.v1.schemas.stock_movement import StockMovementCreate
from fribe_api.v1.services.product import ProductService
from fribe_api.v1.services.sale import SaleService
from fribe_api.v1.services.stock_movement import StockMovementService
from tests.services.test_sale_create import MIN_LENGTH


async def _create_sale_with_initial_payment(
    session_factory: async_sessionmaker[AsyncSession],
    user_id: int,
    category_id: int,
    customer_id: int,
) -> int:
    async with UnitOfWork(session_factory) as uow:
        product_service = ProductService(uow.session, user_id)

        product = await product_service.create(
            ProductCreate(
                name="Produto Teste Pagamento",
                description="Produto para testes de pagamento",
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
                        quantity=Decimal("2.000"),
                    )
                ],
                discount_type=DiscountType.NONE,
                payments=[
                    SalePaymentCreate(
                        method=PaymentMethod.PIX,
                        amount=Decimal("10.00"),
                    )
                ],
            )
        )

        return sale.id


@pytest.mark.asyncio
async def test_concurrent_payments_do_not_exceed_sale_total(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    sale_id = await _create_sale_with_initial_payment(
        concurrency_session_factory,
        concurrency_user_id,
        concurrency_category_id,
        concurrency_customer_id,
    )

    async def execute_payment():
        async with concurrency_session_factory() as session:  # noqa: SIM117
            async with session.begin():
                service = SaleService(session, concurrency_user_id)

                return await service.add_payment(
                    sale_id,
                    SalePaymentCreate(
                        method=PaymentMethod.PIX,
                        amount=Decimal("15.00"),
                    ),
                )

    results = await asyncio.gather(
        execute_payment(),
        execute_payment(),
        return_exceptions=True,
    )

    successful = [
        result for result in results if isinstance(result, SaleResponse)
    ]

    failed = [
        result
        for result in results
        if isinstance(result, PaymentExceedTotalError)
    ]

    assert len(successful) == 1
    assert len(failed) == 1

    async with concurrency_session_factory() as session:
        sale = await session.get(Sale, sale_id)

        assert sale.paid_amount == Decimal("25.00")
        assert sale.remaining_amount == Decimal("5.00")
        assert sale.payment_status == PaymentStatus.PARTIAL.value

        payments_count = await session.scalar(
            select(func.count(SalePayment.id)).where(
                SalePayment.sale_id == sale_id
            )
        )

        assert payments_count == MIN_LENGTH
