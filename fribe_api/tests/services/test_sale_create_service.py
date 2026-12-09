from decimal import Decimal

from pydantic import ValidationError
import pytest
from sqlalchemy import func, select

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.sale import DiscountType, PaymentStatus, Sale, SaleStatus
from fribe_api.models.sale_payment import PaymentMethod, SalePayment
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
    InsufficientSaleStockError,
    InvalidSaleError,
    SaleCustomerNotFoundError,
    SaleProductNotFoundError,
    SaleService,
)
from fribe_api.services.stock_movement import StockMovementService

MIN_LEN = 2


@pytest.mark.asyncio
async def test_create_sale(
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
        stock_service = StockMovementService(uow.session)

        await stock_service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Act: create sale.
    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.NONE,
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

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_amount == Decimal("0.00")
        assert sale.total == Decimal("30.00")
        assert sale.paid_amount == Decimal("0.00")
        assert sale.remaining_amount == Decimal("30.00")

        assert sale.status == SaleStatus.COMPLETED
        assert sale.payment_status == PaymentStatus.PENDING

        assert len(sale.items) == 1
        assert len(sale.payments) == 0

        assert sale.items[0].product_id == product_id
        assert sale.items[0].product_name == "Produto Teste"
        assert sale.items[0].quantity == Decimal("2.000")
        assert sale.items[0].unit_price == Decimal("15.00")
        assert sale.items[0].subtotal == Decimal("30.00")

    # Assert: verify persisted stock and movement.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("8.000")

        movements = (
            (
                await uow.session.execute(
                    select(StockMovement).where(
                        StockMovement.sale_id == sale_id
                    )
                )
            )
            .scalars()
            .all()
        )

        assert len(movements) == 1
        assert movements[0].movement_type == MovementType.EXIT.value
        assert movements[0].reason == MovementReason.SALE.value
        assert movements[0].quantity == Decimal("2.000")


@pytest.mark.asyncio
async def test_create_fully_paid_sale(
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
        stock_service = StockMovementService(uow.session)

        await stock_service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    # Act: create fully paid sale.
    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.NONE,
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

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_amount == Decimal("0.00")
        assert sale.total == Decimal("30.00")

        assert sale.paid_amount == Decimal("30.00")
        assert sale.remaining_amount == Decimal("0.00")

        assert sale.status == SaleStatus.COMPLETED
        assert sale.payment_status == PaymentStatus.PAID

        assert len(sale.items) == 1
        assert len(sale.payments) == 1

        assert sale.payments[0].method == PaymentMethod.PIX
        assert sale.payments[0].amount == Decimal("30.00")

    # Assert: verify persisted payment and stock.
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("8.000")

        payments = (
            (
                await uow.session.execute(
                    select(SalePayment).where(SalePayment.sale_id == sale_id)
                )
            )
            .scalars()
            .all()
        )

        assert len(payments) == 1
        assert payments[0].amount == Decimal("30.00")
        assert payments[0].method == PaymentMethod.PIX.value


@pytest.mark.asyncio
async def test_create_partially_paid_sale(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        stock_service = StockMovementService(uow.session)

        await stock_service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.NONE,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
                payments=[
                    SalePaymentCreate(
                        method=PaymentMethod.CASH,
                        amount=Decimal("10.00"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.total == Decimal("30.00")
        assert sale.paid_amount == Decimal("10.00")
        assert sale.remaining_amount == Decimal("20.00")

        assert sale.status == SaleStatus.COMPLETED
        assert sale.payment_status == PaymentStatus.PARTIAL

        assert len(sale.payments) == 1
        assert sale.payments[0].method == PaymentMethod.CASH
        assert sale.payments[0].amount == Decimal("10.00")


@pytest.mark.asyncio
async def test_create_sale_with_3_percent_discount(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.PERCENT_3,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_type == DiscountType.PERCENT_3
        assert sale.discount_value == Decimal("3.00")
        assert sale.discount_amount == Decimal("0.90")
        assert sale.total == Decimal("29.10")
        assert sale.paid_amount == Decimal("0.00")
        assert sale.remaining_amount == Decimal("29.10")


@pytest.mark.asyncio
async def test_create_sale_with_5_percent_discount(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.PERCENT_5,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_type == DiscountType.PERCENT_5
        assert sale.discount_value == Decimal("5.00")
        assert sale.discount_amount == Decimal("1.50")
        assert sale.total == Decimal("28.50")
        assert sale.paid_amount == Decimal("0.00")
        assert sale.remaining_amount == Decimal("28.50")


@pytest.mark.asyncio
async def test_create_sale_with_fixed_discount(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.FIXED,
                fixed_discount=Decimal("5.00"),
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_type == DiscountType.FIXED
        assert sale.discount_value == Decimal("5.00")
        assert sale.discount_amount == Decimal("5.00")
        assert sale.total == Decimal("25.00")
        assert sale.paid_amount == Decimal("0.00")
        assert sale.remaining_amount == Decimal("25.00")


@pytest.mark.asyncio
async def test_create_sale_with_fixed_discount_greater_than_gross_total(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    with pytest.raises(InvalidSaleError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=customer_id,
                    discount_type=DiscountType.FIXED,
                    fixed_discount=Decimal("35.00"),
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("2.000"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_sale_without_customer_and_payment(
    test_session_factory,
    product_data,
    test_user_id,
):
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

    with pytest.raises(InvalidSaleError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=None,
                    discount_type=DiscountType.NONE,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("2.000"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_fully_paid_sale_without_customer(
    test_session_factory,
    product_data,
    test_user_id,
):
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

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=None,
                discount_type=DiscountType.NONE,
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

        assert sale.customer_id is None
        assert sale.total == Decimal("30.00")
        assert sale.paid_amount == Decimal("30.00")
        assert sale.remaining_amount == Decimal("0.00")
        assert sale.payment_status == PaymentStatus.PAID


@pytest.mark.asyncio
async def test_create_partially_paid_sale_without_customer(
    test_session_factory,
    product_data,
    test_user_id,
):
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

    with pytest.raises(InvalidSaleError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=None,
                    discount_type=DiscountType.NONE,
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


@pytest.mark.asyncio
async def test_create_sale_with_payments_greater_than_total(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    with pytest.raises(InvalidSaleError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=customer_id,
                    discount_type=DiscountType.NONE,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("2.000"),
                        )
                    ],
                    payments=[
                        SalePaymentCreate(
                            method=PaymentMethod.PIX,
                            amount=Decimal("20.00"),
                        ),
                        SalePaymentCreate(
                            method=PaymentMethod.CASH,
                            amount=Decimal("15.00"),
                        ),
                    ],
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_sale_with_multiple_payments(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.NONE,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
                payments=[
                    SalePaymentCreate(
                        method=PaymentMethod.PIX,
                        amount=Decimal("20.00"),
                    ),
                    SalePaymentCreate(
                        method=PaymentMethod.CASH,
                        amount=Decimal("10.00"),
                    ),
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.total == Decimal("30.00")
        assert sale.paid_amount == Decimal("30.00")
        assert sale.remaining_amount == Decimal("0.00")
        assert sale.payment_status == PaymentStatus.PAID
        assert len(sale.payments) == MIN_LEN


@pytest.mark.asyncio
async def test_create_sale_with_multiple_partial_payments(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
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

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.NONE,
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

        assert sale.total == Decimal("30.00")
        assert sale.paid_amount == Decimal("15.00")
        assert sale.remaining_amount == Decimal("15.00")
        assert sale.payment_status == PaymentStatus.PARTIAL
        assert len(sale.payments) == MIN_LEN


@pytest.mark.asyncio
async def test_create_sale_with_insufficient_stock(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("1.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

    with pytest.raises(InsufficientSaleStockError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=customer_id,
                    discount_type=DiscountType.NONE,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("2.000"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )

    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("1.000")

        sale_count = await uow.session.scalar(select(func.count(Sale.id)))

        assert sale_count == 0


@pytest.mark.asyncio
async def test_create_sale_with_nonexistent_product(
    test_session_factory,
    test_user_id,
    customer_id,
):
    with pytest.raises(SaleProductNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=customer_id,
                    items=[
                        SaleItemCreate(
                            product_id=999999,
                            quantity=Decimal("1.000"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_sale_with_nonexistent_customer(
    test_session_factory,
    test_user_id,
    product_data,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)

        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product.id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        product_id = product.id

    with pytest.raises(SaleCustomerNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=999999,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("1.000"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_sale_with_fractional_quantity_for_unit_product(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)

        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product.id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        product_id = product.id

    with pytest.raises(ValueError):
        async with UnitOfWork(test_session_factory) as uow:
            service = SaleService(uow.session)

            await service.create(
                SaleCreate(
                    customer_id=customer_id,
                    items=[
                        SaleItemCreate(
                            product_id=product_id,
                            quantity=Decimal("1.500"),
                        )
                    ],
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_sale_with_fractional_quantity_for_kg_product(
    test_session_factory,
    product_kg_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_kg_data)

        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product.id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("1.500"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.items[0].quantity == Decimal("1.500")
        assert sale.items[0].unit_of_measure == "kg"
        assert sale.items[0].subtotal == Decimal("22.50")


@pytest.mark.asyncio
async def test_create_sale_with_duplicate_products(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)

        with pytest.raises(ValueError):
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product.id,
                        quantity=Decimal("1.000"),
                    ),
                    SaleItemCreate(
                        product_id=product.id,
                        quantity=Decimal("2.000"),
                    ),
                ],
            )


@pytest.mark.asyncio
async def test_create_sale_with_fixed_discount_equal_to_gross_total(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)

        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product.id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.FIXED,
                fixed_discount=Decimal("30.00"),
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("2.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.gross_total == Decimal("30.00")
        assert sale.discount_amount == Decimal("30.00")
        assert sale.total == Decimal("0.00")
        assert sale.paid_amount == Decimal("0.00")
        assert sale.remaining_amount == Decimal("0.00")
        assert sale.payment_status == PaymentStatus.PAID


@pytest.mark.asyncio
async def test_create_sale_with_3_percent_discount_rounding(
    test_session_factory,
    product_data,
    test_user_id,
    customer_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)

        await StockMovementService(uow.session).create(
            StockMovementCreate(
                product_id=product.id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = SaleService(uow.session)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                discount_type=DiscountType.PERCENT_3,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("1.000"),
                    )
                ],
            ),
            user_id=test_user_id,
        )

        assert sale.gross_total == Decimal("15.00")
        assert sale.discount_amount == Decimal("0.45")
        assert sale.total == Decimal("14.55")


def test_create_sale_with_zero_quantity(
    product_data,
    category_id,
):
    with pytest.raises(ValidationError):
        SaleCreate(
            items=[
                SaleItemCreate(
                    product_id=1,
                    quantity=Decimal("0.000"),
                )
            ],
        )


def test_create_sale_with_negative_quantity():
    with pytest.raises(ValidationError):
        SaleCreate(
            items=[
                SaleItemCreate(
                    product_id=1,
                    quantity=Decimal("-1.000"),
                )
            ],
        )


def test_create_sale_without_items():
    with pytest.raises(ValidationError):
        SaleCreate(
            items=[],
        )


def test_create_sale_with_zero_fixed_discount():
    with pytest.raises(ValidationError):
        SaleCreate(
            discount_type=DiscountType.FIXED,
            fixed_discount=Decimal("0.00"),
            items=[
                SaleItemCreate(
                    product_id=1,
                    quantity=Decimal("1.000"),
                )
            ],
        )


def test_create_sale_with_invalid_percent_discount_value():
    with pytest.raises(ValidationError):
        SaleCreate(
            discount_type=DiscountType.PERCENT_3,
            fixed_discount=Decimal("5.00"),
            items=[
                SaleItemCreate(
                    product_id=1,
                    quantity=Decimal("1.000"),
                )
            ],
        )
