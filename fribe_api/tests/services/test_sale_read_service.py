from decimal import Decimal

import pytest

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.sale import PaymentStatus, SaleStatus
from fribe_api.models.sale_payment import PaymentMethod
from fribe_api.models.stock_movement import MovementReason, MovementType
from fribe_api.schemas.sale import SaleCreate
from fribe_api.schemas.sale_item import SaleItemCreate
from fribe_api.schemas.sale_payment import SalePaymentCreate
from fribe_api.schemas.stock_movement import StockMovementCreate
from fribe_api.services.product import ProductService
from fribe_api.services.sale import SaleNotFoundError, SaleService
from fribe_api.services.stock_movement import StockMovementService

MIN_LEN = 2

@pytest.mark.asyncio
async def test_get_sale_by_id(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    # Arrange: add initial stock.
    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Arrange: create sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
                payments=[
                    SalePaymentCreate(
                        method=PaymentMethod.PIX,
                        amount=Decimal("10.00"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Act: retrieve sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).get_by_id(sale_id)

        assert sale.id == sale_id
        assert sale.user_id == test_user_id
        assert sale.customer_id == customer_id

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_amount == Decimal("0.00")
        assert sale.total == Decimal("30.00")

        assert sale.paid_amount == Decimal("10.00")
        assert sale.remaining_amount == Decimal("20.00")

        assert sale.status == SaleStatus.COMPLETED
        assert sale.payment_status == PaymentStatus.PARTIAL

@pytest.mark.asyncio
async def test_get_sale_by_id_not_found(
    test_session_factory,
):
    with pytest.raises(SaleNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            await SaleService(uow.session).get_by_id(999999)

@pytest.mark.asyncio
async def test_get_sale_by_id_loads_items_and_payments(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    # Arrange: add initial stock.
    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Arrange: create sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
                payments=[
                    SalePaymentCreate(
                        method=PaymentMethod.PIX,
                        amount=Decimal("10.00"),
                    ),
                    SalePaymentCreate(
                        method=PaymentMethod.CASH,
                        amount=Decimal("5.00"),
                    ),
                ],
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Act: retrieve sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).get_by_id(sale_id)

        assert len(sale.items) == 1
        assert len(sale.payments) == MIN_LEN

        item = sale.items[0]

        assert item.product_id == product_id
        assert item.product_name == "Produto Teste"
        assert item.quantity == Decimal("2.000")
        assert item.unit_price == Decimal("15.00")
        assert item.subtotal == Decimal("30.00")

        payments = {
            payment.method: payment.amount
            for payment in sale.payments
        }

        assert payments == {
            PaymentMethod.PIX.value: Decimal("10.00"),
            PaymentMethod.CASH.value: Decimal("5.00"),
        }

@pytest.mark.asyncio
async def test_get_cancelled_sale_by_id(
    test_session_factory,
    product_data,
    test_user_id,
    test_admin_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    # Arrange: add initial stock.
    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Arrange: create sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
                payments=[
                    SalePaymentCreate(
                        method=PaymentMethod.PIX,
                        amount=Decimal("10.00"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

        original_total = sale.total
        original_paid_amount = sale.paid_amount

    # Arrange: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        await SaleService(uow.session).cancel(
            sale_id,
            test_admin_id,
        )

    # Act: retrieve cancelled sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).get_by_id(sale_id)

        assert sale.id == sale_id
        assert sale.status == SaleStatus.CANCELLED
        assert sale.cancelled_at is not None

        assert sale.user_id == test_user_id
        assert sale.customer_id == customer_id

        assert sale.total == original_total
        assert sale.paid_amount == original_paid_amount

        assert len(sale.items) == 1
        assert len(sale.payments) == 1

        assert sale.items[0].product_id == product_id
        assert sale.items[0].quantity == Decimal("2.000")

        assert sale.payments[0].method == PaymentMethod.PIX.value
        assert sale.payments[0].amount == Decimal("10.00")
