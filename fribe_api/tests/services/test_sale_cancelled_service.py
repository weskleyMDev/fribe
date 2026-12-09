
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import patch

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.product import Product
from fribe_api.models.sale import DiscountType, PaymentStatus, Sale, SaleStatus
from fribe_api.models.sale_payment import PaymentMethod
from fribe_api.models.stock_movement import (
    MovementReason,
    MovementType,
    StockMovement,
)
from fribe_api.schemas.sale import SaleCreate
from fribe_api.schemas.sale_item import SaleItemCreate
from fribe_api.schemas.sale_payment import SalePaymentCreate
from fribe_api.schemas.stock_movement import StockMovementCreate
from fribe_api.services.product import ProductService
from fribe_api.services.sale import (
    SaleAlreadyCancelledError,
    SaleNotFoundError,
    SaleProductNotFoundError,
    SaleService,
)
from fribe_api.services.stock_movement import StockMovementService

MIN_LEN = 2
COUNTER = 3

@pytest.mark.asyncio
async def test_cancel_sale(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)
        sale = await service.cancel(sale_id, test_user_id)

        assert sale.status == SaleStatus.CANCELLED
        assert sale.cancelled_at is not None

        assert sale.total == Decimal("30.00")
        assert len(sale.items) == 1
        assert len(sale.payments) == 0

    # Assert: verify restored stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(
            product_id
        )

        assert product.quantity == Decimal("10.000")

        movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id
                )
            )
        ).scalars().all()

        assert len(movements) == MIN_LEN

        cancellation_movement = [
            movement
            for movement in movements
            if movement.reason
            == MovementReason.SALE_CANCELLATION.value
        ]

        assert len(cancellation_movement) == 1
        assert (
            cancellation_movement[0].movement_type
            == MovementType.ENTRY.value
        )
        assert cancellation_movement[0].quantity == Decimal("2.000")


@pytest.mark.asyncio
async def test_cancel_sale_twice(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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
            ),
            user_id=test_user_id,
        )
        sale_id = sale.id

    # First cancellation.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )
        first_cancelled_at = sale.cancelled_at

    # Second cancellation must fail.
    with pytest.raises(SaleAlreadyCancelledError):
        async with UnitOfWork(test_session_factory) as uow:
            await SaleService(uow.session).cancel(
                sale_id, test_user_id
            )

    # Assert: stock was restored only once.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(
            product_id
        )
        assert product.quantity == Decimal("10.000")

        result = await uow.session.execute(
            select(Sale).where(Sale.id == sale_id)
        )
        sale = result.scalar_one()

        assert sale.status == SaleStatus.CANCELLED
        assert sale.cancelled_at == first_cancelled_at

        movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id
                )
            )
        ).scalars().all()

        assert len(movements) == MIN_LEN


@pytest.mark.asyncio
async def test_cancel_partially_paid_sale(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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

    # Arrange: create partially paid sale.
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

        assert sale.payment_status == PaymentStatus.PARTIAL
        assert sale.paid_amount == Decimal("10.00")
        assert sale.remaining_amount == Decimal("20.00")

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )

        assert sale.status == SaleStatus.CANCELLED
        assert sale.payment_status == PaymentStatus.PARTIAL
        assert sale.paid_amount == Decimal("10.00")
        assert sale.remaining_amount == Decimal("20.00")

        assert len(sale.payments) == 1
        assert sale.payments[0].amount == Decimal("10.00")

    # Assert: verify stock restoration.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(
            product_id
        )

        assert product.quantity == Decimal("10.000")

        movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id
                )
            )
        ).scalars().all()

        assert len(movements) == MIN_LEN


@pytest.mark.asyncio
async def test_cancel_fully_paid_sale(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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

    # Arrange: create fully paid sale.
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

        assert sale.payment_status == PaymentStatus.PAID
        assert sale.paid_amount == Decimal("30.00")

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )

        assert sale.status == SaleStatus.CANCELLED
        assert sale.payment_status == PaymentStatus.PAID
        assert sale.paid_amount == Decimal("30.00")
        assert sale.remaining_amount == Decimal("0.00")

        assert len(sale.payments) == 1
        assert sale.payments[0].amount == Decimal("30.00")

    # Assert: verify stock restoration.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(
            product_id
        )

        assert product.quantity == Decimal("10.000")

        movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id
                )
            )
        ).scalars().all()

        assert len(movements) == MIN_LEN


@pytest.mark.asyncio
async def test_cancel_nonexistent_sale(
    test_session_factory,
    test_user_id,
):
    with pytest.raises(SaleNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            await SaleService(uow.session).cancel(
                sale_id=999999,
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_cancel_sale_with_multiple_products(
    test_session_factory,
    product_data,
    second_category_id,
    test_user_id,
    customer_id,
):
    # Arrange: create two products.
    async with UnitOfWork(test_session_factory) as uow:
        product_service = ProductService(uow.session)

        product1 = await product_service.create(product_data)

        second_product_data = product_data.model_copy(
            update={
                "sku": "PROD-002",
                "name": "Segundo Produto",
                "category_id": second_category_id,
            }
        )

        product2 = await product_service.create(
            second_product_data
        )

        product1_id = product1.id
        product2_id = product2.id

    # Arrange: add initial stock.
    async with UnitOfWork(test_session_factory) as uow:
        stock_service = StockMovementService(uow.session)

        for product_id in (product1_id, product2_id):
            await stock_service.create(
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
                        product_id=product1_id,
                        quantity=Decimal("2.000"),
                    ),
                    SaleItemCreate(
                        product_id=product2_id,
                        quantity=Decimal("3.000"),
                    ),
                ],
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )

        assert sale.status == SaleStatus.CANCELLED
        assert len(sale.items) == MIN_LEN

    # Assert: verify restored stock.
    async with UnitOfWork(test_session_factory) as uow:
        product_service = ProductService(uow.session)

        product1 = await product_service.get_by_id(product1_id)
        product2 = await product_service.get_by_id(product2_id)

        assert product1.quantity == Decimal("10.000")
        assert product2.quantity == Decimal("10.000")

        movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id,
                    StockMovement.reason
                    == MovementReason.SALE_CANCELLATION.value,
                )
            )
        ).scalars().all()

        assert len(movements) == MIN_LEN

        quantities = {
            movement.product_id: movement.quantity
            for movement in movements
        }

        assert quantities[product1_id] == Decimal("2.000")
        assert quantities[product2_id] == Decimal("3.000")



@pytest.mark.asyncio
async def test_cancel_sale_preserves_sale_history(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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

    # Arrange: create sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.PERCENT_3,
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

        original_gross_total = sale.gross_total
        original_discount_amount = sale.discount_amount
        original_total = sale.total
        original_paid_amount = sale.paid_amount
        original_item = sale.items[0]

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )

    # Assert: verify persisted history.
    async with UnitOfWork(test_session_factory) as uow:
        result = await uow.session.execute(
            select(Sale)
            .where(Sale.id == sale_id)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
        )

        sale = result.scalar_one()

        assert sale.status == SaleStatus.CANCELLED

        assert sale.gross_total == original_gross_total
        assert sale.discount_amount == original_discount_amount
        assert sale.total == original_total
        assert sale.paid_amount == original_paid_amount

        assert len(sale.items) == 1
        assert sale.items[0].product_id == original_item.product_id
        assert sale.items[0].product_name == original_item.product_name
        assert sale.items[0].quantity == original_item.quantity
        assert sale.items[0].unit_price == original_item.unit_price
        assert sale.items[0].subtotal == original_item.subtotal

        assert len(sale.payments) == 1
        assert sale.payments[0].amount == Decimal("10.00")
        assert sale.payments[0].method == PaymentMethod.PIX.value

        assert sale.cancelled_at is not None


@pytest.mark.asyncio
async def test_cancel_sale_records_cancellation_user(
    test_session_factory,
    product_data,
    test_user_id,
    test_admin_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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
            ),
            user_id=test_user_id,
        )
        sale_id = sale.id

    # Act: cancel sale with another user.
    async with UnitOfWork(test_session_factory) as uow:
        await SaleService(uow.session).cancel(
            sale_id, test_admin_id,
        )

    # Assert: verify cancellation movement user.
    async with UnitOfWork(test_session_factory) as uow:
        movement = await uow.session.scalar(
            select(StockMovement).where(
                StockMovement.sale_id == sale_id,
                StockMovement.reason
                == MovementReason.SALE_CANCELLATION.value,
            )
        )

        assert movement is not None
        assert movement.user_id == test_admin_id

@pytest.mark.asyncio
async def test_cancel_sale_with_missing_product(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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
            ),
            user_id=test_user_id,
        )
        sale_id = sale.id

    # Act: simulate product unavailable during cancellation.
    with pytest.raises(SaleProductNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)
            original_execute = uow.session.execute
            execute_count = 0

            async def execute_with_missing_product(
                statement, *args, **kwargs
            ):
                nonlocal execute_count
                execute_count += 1

                # Third query retrieves products.
                if execute_count == COUNTER:
                    statement = statement.where(
                        Product.id != product_id
                    )

                return await original_execute(
                    statement, *args, **kwargs
                )

            with patch.object(
                uow.session,
                "execute",
                new=execute_with_missing_product,
            ):
                await service.cancel(sale_id, test_user_id)

    # Assert: sale remains unchanged.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await uow.session.scalar(
            select(Sale).where(Sale.id == sale_id)
        )

        assert sale.status == SaleStatus.COMPLETED
        assert sale.cancelled_at is None

@pytest.mark.asyncio
async def test_cancel_sale_does_not_partially_restore_stock(
    test_session_factory,
    product_data,
    second_category_id,
    test_user_id,
    customer_id,
):
    # Arrange: create two products.
    async with UnitOfWork(test_session_factory) as uow:
        product_service = ProductService(uow.session)

        product1 = await product_service.create(product_data)

        second_product_data = product_data.model_copy(
            update={
                "sku": "PROD-002",
                "name": "Segundo Produto",
                "category_id": second_category_id,
            }
        )

        product2 = await product_service.create(
            second_product_data
        )

        product1_id = product1.id
        product2_id = product2.id

    # Arrange: add initial stock.
    async with UnitOfWork(test_session_factory) as uow:
        stock_service = StockMovementService(uow.session)

        for product_id in (product1_id, product2_id):
            await stock_service.create(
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
                        product_id=product1_id,
                        quantity=Decimal("2.000"),
                    ),
                    SaleItemCreate(
                        product_id=product2_id,
                        quantity=Decimal("3.000"),
                    ),
                ],
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Act: simulate second product unavailable.
    with pytest.raises(SaleProductNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)
            original_execute = uow.session.execute
            execute_count = 0

            async def execute_with_missing_product(
                statement, *args, **kwargs
            ):
                nonlocal execute_count
                execute_count += 1

                if execute_count == COUNTER:
                    statement = statement.where(
                        Product.id != product2_id
                    )

                return await original_execute(
                    statement, *args, **kwargs
                )

            with patch.object(
                uow.session,
                "execute",
                new=execute_with_missing_product,
            ):
                await service.cancel(sale_id, test_user_id)

    # Assert: neither product has modified stock.
    async with UnitOfWork(test_session_factory) as uow:
        product_service = ProductService(uow.session)

        product1 = await product_service.get_by_id(product1_id)
        product2 = await product_service.get_by_id(product2_id)

        assert product1.quantity == Decimal("8.000")
        assert product2.quantity == Decimal("7.000")

        sale = await uow.session.scalar(
            select(Sale).where(Sale.id == sale_id)
        )

        assert sale.status == SaleStatus.COMPLETED
        assert sale.cancelled_at is None

        cancellation_movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id,
                    StockMovement.reason
                    == MovementReason.SALE_CANCELLATION.value,
                )
            )
        ).scalars().all()

        assert len(cancellation_movements) == 0

@pytest.mark.asyncio
async def test_cancel_sale_movement_references_correct_product_and_sale(
    test_session_factory,
    product_data,
    second_category_id,
    test_user_id,
    customer_id,
):
    # Arrange: create products.
    async with UnitOfWork(test_session_factory) as uow:
        product_service = ProductService(uow.session)

        product1 = await product_service.create(product_data)

        second_product_data = product_data.model_copy(
            update={
                "sku": "PROD-002",
                "name": "Segundo Produto",
                "category_id": second_category_id,
            }
        )

        product2 = await product_service.create(
            second_product_data
        )

        product_ids = {product1.id, product2.id}

    # Arrange: add stock.
    async with UnitOfWork(test_session_factory) as uow:
        stock_service = StockMovementService(uow.session)

        for product_id in product_ids:
            await stock_service.create(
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
                        product_id=product1.id,
                        quantity=Decimal("2.000"),
                    ),
                    SaleItemCreate(
                        product_id=product2.id,
                        quantity=Decimal("3.000"),
                    ),
                ],
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )

    # Assert: verify movement references.
    async with UnitOfWork(test_session_factory) as uow:
        movements = (
            await uow.session.execute(
                select(StockMovement).where(
                    StockMovement.sale_id == sale_id,
                    StockMovement.reason
                    == MovementReason.SALE_CANCELLATION.value,
                )
            )
        ).scalars().all()

        assert len(movements) == MIN_LEN

        assert {movement.product_id for movement in movements} == product_ids

        for movement in movements:
            assert movement.sale_id == sale_id
            assert movement.user_id == test_user_id
            assert movement.movement_type == MovementType.ENTRY.value
            assert movement.reason == MovementReason.SALE_CANCELLATION.value

        quantities = {
            movement.product_id: movement.quantity
            for movement in movements
        }

        assert quantities[product1.id] == Decimal("2.000")
        assert quantities[product2.id] == Decimal("3.000")

@pytest.mark.asyncio
async def test_cancel_sale_does_not_modify_other_product_fields(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
        product_id = product.id

    # Arrange: add stock.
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
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

    # Arrange: capture original product data.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(
            product_id
        )

        original_data = {
            "sku": product.sku,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "cost_price": product.cost_price,
            "minimum_quantity": product.minimum_quantity,
            "unit_of_measure": product.unit_of_measure,
            "category_id": product.category_id,
        }

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        await SaleService(uow.session).cancel(
            sale_id, test_user_id
        )

    # Assert: verify product data.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(
            product_id
        )

        for field, expected_value in original_data.items():
            assert getattr(product, field) == expected_value

        assert product.quantity == Decimal("10.000")

@pytest.mark.asyncio
async def test_cancel_sale_without_items(
    test_session_factory,
    test_user_id,
):
    # Arrange: create sale directly in database.
    async with UnitOfWork(test_session_factory) as uow:
        sale = Sale(
            gross_total=Decimal("0.00"),
            discount_type=DiscountType.NONE.value,
            discount_value=Decimal("0.00"),
            discount_amount=Decimal("0.00"),
            total=Decimal("0.00"),
            paid_amount=Decimal("0.00"),
            status=SaleStatus.COMPLETED.value,
            payment_status=PaymentStatus.PAID.value,
            user_id=test_user_id,
            customer_id=None,
            completed_at=datetime.now(UTC),
        )

        uow.session.add(sale)
        await uow.session.flush()

        sale_id = sale.id

    # Act: cancel sale.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).cancel(
            sale_id,
            test_user_id,
        )

        assert sale.status == SaleStatus.CANCELLED
        assert sale.cancelled_at is not None
        assert len(sale.items) == 0
        assert len(sale.payments) == 0

    # Assert: no stock movements were created.
    async with UnitOfWork(test_session_factory) as uow:
        movements = await uow.session.scalar(
            select(func.count(StockMovement.id)).where(
                StockMovement.sale_id == sale_id
            )
        )

        assert movements == 0

@pytest.mark.asyncio
async def test_cancel_sale_preserves_sale_creation_user(
    test_session_factory,
    product_data,
    test_user_id,
    test_admin_id,
    customer_id,
):
    # Arrange: create product.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(
            product_data
        )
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

    # Arrange: create sale with original user.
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
            ),
            user_id=test_user_id,
        )

        sale_id = sale.id

        assert sale.user_id == test_user_id

    # Act: cancel sale with another user.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await SaleService(uow.session).cancel(
            sale_id,
            test_admin_id,
        )

        assert sale.status == SaleStatus.CANCELLED

    # Assert: verify original sale user and cancellation user.
    async with UnitOfWork(test_session_factory) as uow:
        sale = await uow.session.scalar(
            select(Sale).where(Sale.id == sale_id)
        )

        movement = await uow.session.scalar(
            select(StockMovement).where(
                StockMovement.sale_id == sale_id,
                StockMovement.reason
                == MovementReason.SALE_CANCELLATION.value,
            )
        )

        assert sale is not None
        assert movement is not None

        assert sale.user_id == test_user_id
        assert movement.user_id == test_admin_id
