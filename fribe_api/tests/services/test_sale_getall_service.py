
from decimal import Decimal

import pytest

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.sale import SaleStatus
from fribe_api.models.sale_payment import PaymentMethod
from fribe_api.models.stock_movement import MovementReason, MovementType
from fribe_api.schemas.sale import SaleCreate
from fribe_api.schemas.sale_item import SaleItemCreate
from fribe_api.schemas.sale_payment import SalePaymentCreate
from fribe_api.schemas.stock_movement import StockMovementCreate
from fribe_api.services.product import ProductService
from fribe_api.services.sale import SaleService
from fribe_api.services.stock_movement import StockMovementService


@pytest.mark.asyncio
async def test_get_all_sales(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("20.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Arrange: create two sales.
    sale_ids = []

    for quantity in (Decimal("2.000"), Decimal("3.000")):
        async with UnitOfWork(test_session_factory) as uow:
            sale = await SaleService(uow.session).create(
                SaleCreate(
                    customer_id=customer_id,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=quantity,
                        )
                    ],
                ),
                user_id=test_user_id,
            )
            sale_ids.append(sale.id)

    # Act: retrieve all sales.
    async with UnitOfWork(test_session_factory) as uow:
        sales = await SaleService(uow.session).get_all()

        # Assert.
        assert len(sales) == 2
        assert {sale.id for sale in sales} == set(sale_ids)


@pytest.mark.asyncio
async def test_get_all_sales_empty(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        sales = await SaleService(uow.session).get_all()

        assert sales == []
        assert isinstance(sales, list)


@pytest.mark.asyncio
async def test_get_all_sales_loads_items_and_payments(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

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

    # Arrange: create sale with payment.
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
                        amount=Decimal("30.00"),
                    )
                ],
            ),
            user_id=test_user_id,
        )
        sale_id = sale.id

    # Act: retrieve sales.
    async with UnitOfWork(test_session_factory) as uow:
        sales = await SaleService(uow.session).get_all()

        # Assert.
        assert len(sales) == 1

        sale = sales[0]

        assert sale.id == sale_id

        assert len(sale.items) == 1
        assert sale.items[0].product_id == product_id
        assert sale.items[0].quantity == Decimal("2.000")

        assert len(sale.payments) == 1
        assert sale.payments[0].method == PaymentMethod.PIX.value
        assert sale.payments[0].amount == Decimal("30.00")


@pytest.mark.asyncio
async def test_get_all_sales_ordered_by_created_at(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("20.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Arrange: create three sales.
    sale_ids = []

    for _ in range(3):
        async with UnitOfWork(test_session_factory) as uow:
            sale = await SaleService(uow.session).create(
                SaleCreate(
                    customer_id=customer_id,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("1.000"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )
            sale_ids.append(sale.id)

    # Act.
    async with UnitOfWork(test_session_factory) as uow:
        sales = await SaleService(uow.session).get_all()

        # Assert.
        assert len(sales) == 3

        returned_ids = [sale.id for sale in sales]

        assert returned_ids == list(reversed(sale_ids))


@pytest.mark.asyncio
async def test_get_all_sales_includes_cancelled_sales(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("20.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Arrange: create two sales.
    async with UnitOfWork(test_session_factory) as uow:
        sale1 = await SaleService(uow.session).create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )
        cancelled_sale_id = sale1.id

    async with UnitOfWork(test_session_factory) as uow:
        sale2 = await SaleService(uow.session).create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("3.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )
        active_sale_id = sale2.id

    # Arrange: cancel first sale.
    async with UnitOfWork(test_session_factory) as uow:
        await SaleService(uow.session).cancel(
            cancelled_sale_id,
            test_user_id,
        )

    # Act.
    async with UnitOfWork(test_session_factory) as uow:
        sales = await SaleService(uow.session).get_all()

        # Assert.
        assert len(sales) == 2

        sales_by_id = {sale.id: sale for sale in sales}

        assert cancelled_sale_id in sales_by_id
        assert active_sale_id in sales_by_id

        assert (
            sales_by_id[cancelled_sale_id].status
            == SaleStatus.CANCELLED
        )

        assert (
            sales_by_id[active_sale_id].status
            == SaleStatus.COMPLETED
        )
