from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from fribe_api.v1.core.exceptions.sale import (
    CustomerRequiredError,
    InsufficientSaleStockError,
    InvalidDiscountTypeError,
    InvalidFixedDiscountError,
    PaymentExceedTotalError,
    SaleAlreadyCancelledError,
    SaleAlreadyPaidError,
    SaleCustomerNotFoundError,
    SaleNotFoundError,
    SalePaymentNotAllowedError,
    SaleProductNotFoundError,
)
from fribe_api.v1.enums.sale import SaleStatus
from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
from fribe_api.v1.models.customer import Customer
from fribe_api.v1.models.product import Product
from fribe_api.v1.models.sale import DiscountType, PaymentStatus, Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.models.stock_movement import StockMovement
from fribe_api.v1.schemas.product import validate_unit_quantity
from fribe_api.v1.schemas.sale import SaleCreate
from fribe_api.v1.schemas.sale_payment import SalePaymentCreate

CENT = Decimal("0.01")
ZERO = Decimal("0.00")


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


class SaleService:
    def __init__(self, session: AsyncSession, user_id: int) -> None:
        self.session = session
        self.user_id = user_id

    @staticmethod
    def _calculate_discount(
        discount_type: DiscountType,
        discount_value: Decimal,
        gross_total: Decimal,
    ) -> tuple[Decimal, Decimal]:
        if discount_type == DiscountType.NONE:
            return ZERO, ZERO

        if discount_type == DiscountType.PERCENT_3:
            discount_value = Decimal("3.00")
            discount_amount = _money(gross_total * Decimal("0.03"))
        elif discount_type == DiscountType.PERCENT_5:
            discount_value = Decimal("5.00")
            discount_amount = _money(gross_total * Decimal("0.05"))

        elif discount_type == DiscountType.FIXED:
            if discount_value <= ZERO:
                raise InvalidFixedDiscountError
            if discount_value > gross_total:
                raise InvalidFixedDiscountError
            discount_amount = discount_value

        else:
            raise InvalidDiscountTypeError

        return discount_value, discount_amount

    @staticmethod
    def _calculate_payment_status(
        total: Decimal, paid_amount: Decimal
    ) -> PaymentStatus:
        if paid_amount == total:
            return PaymentStatus.PAID

        if paid_amount == ZERO:
            return PaymentStatus.PENDING

        return PaymentStatus.PARTIAL

    async def create(self, data: SaleCreate) -> Sale:  # noqa: PLR0912
        if data.customer_id is not None:
            customer_exists = await self.session.scalar(
                select(Customer.id).where(Customer.id == data.customer_id)
            )

            if customer_exists is None:
                raise SaleCustomerNotFoundError

        products_ids = sorted(item.product_id for item in data.items)

        result = await self.session.execute(
            select(Product)
            .where(Product.id.in_(products_ids))
            .order_by(Product.id)
            .with_for_update()
        )

        products = {product.id: product for product in result.scalars().all()}

        item_data: list[Any] = []
        gross_total = ZERO

        for item in data.items:
            product = products.get(item.product_id)
            if product is None:
                raise SaleProductNotFoundError(item.product_id)

            validate_unit_quantity(product.unit_of_measure, item.quantity)

            if product.quantity < item.quantity:
                raise InsufficientSaleStockError(product.name)

            unit_price = product.price
            subtotal = _money(item.quantity * unit_price)

            gross_total += subtotal

            item_data.append(
                {
                    "product": product,
                    "quantity": item.quantity,
                    "unit_price": unit_price,
                    "subtotal": subtotal,
                }
            )

        gross_total = _money(gross_total)

        if data.discount_type == DiscountType.NONE:
            discount_value = ZERO

        elif data.discount_type == DiscountType.PERCENT_3:
            discount_value = Decimal("3.00")

        elif data.discount_type == DiscountType.PERCENT_5:
            discount_value = Decimal("5.00")

        elif data.discount_type == DiscountType.FIXED:
            if data.fixed_discount is None:
                raise InvalidFixedDiscountError
            discount_value = data.fixed_discount

        else:
            raise InvalidDiscountTypeError

        discount_value, discount_amount = self._calculate_discount(
            data.discount_type,
            discount_value,
            gross_total,
        )

        total = _money(gross_total - discount_amount)

        paid_amount = _money(
            sum((payment.amount for payment in data.payments), ZERO)
        )

        if paid_amount > total:
            raise PaymentExceedTotalError

        remaining_amount = total - paid_amount

        if remaining_amount > ZERO and data.customer_id is None:
            raise CustomerRequiredError

        payment_status = self._calculate_payment_status(total, paid_amount)

        completed_at = datetime.now(UTC)

        sale = Sale(
            gross_total=gross_total,
            discount_type=data.discount_type.value,
            discount_value=discount_value,
            discount_amount=discount_amount,
            total=total,
            paid_amount=paid_amount,
            status=SaleStatus.COMPLETED.value,
            payment_status=payment_status.value,
            user_id=self.user_id,
            customer_id=data.customer_id,
            completed_at=completed_at,
        )

        self.session.add(sale)
        await self.session.flush()

        for item in item_data:
            product = item["product"]

            sale_item = SaleItem(
                sale_id=sale.id,
                product_id=product.id,
                product_name=product.name,
                unit_of_measure=product.unit_of_measure,
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["subtotal"],
            )

            self.session.add(sale_item)
            product.quantity -= item["quantity"]

            movement = StockMovement(
                movement_type=MovementType.EXIT.value,
                quantity=item["quantity"],
                reason=MovementReason.SALE.value,
                product_id=product.id,
                user_id=self.user_id,
                sale_id=sale.id,
            )

            self.session.add(movement)

        for payment in data.payments:
            sale_payment = SalePayment(
                sale_id=sale.id,
                method=payment.method.value,
                amount=payment.amount,
            )

            self.session.add(sale_payment)

        await self.session.flush()

        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale.id)
            .options(selectinload(Sale.items), selectinload(Sale.payments))
        )

        return result.scalar_one()

    async def cancel(self, sale_id: int) -> Sale:
        result = await self.session.execute(
            select(Sale).where(Sale.id == sale_id).with_for_update()
        )

        sale = result.scalar_one_or_none()

        if sale is None:
            raise SaleNotFoundError

        if sale.status == SaleStatus.CANCELLED.value:
            raise SaleAlreadyCancelledError

        result = await self.session.execute(
            select(SaleItem)
            .where(SaleItem.sale_id == sale_id)
            .order_by(SaleItem.product_id)
        )

        sale_items = result.scalars().all()

        product_ids = sorted(item.product_id for item in sale_items)

        result = await self.session.execute(
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
            .with_for_update()
        )

        products = {product.id: product for product in result.scalars().all()}

        for item in sale_items:
            if item.product_id not in products:
                raise SaleProductNotFoundError(item.product_id)
        for item in sale_items:
            product = products[item.product_id]

            product.quantity += item.quantity

            movement = StockMovement(
                movement_type=MovementType.ENTRY.value,
                quantity=item.quantity,
                reason=MovementReason.SALE_CANCELLATION.value,
                product_id=product.id,
                user_id=self.user_id,
                sale_id=sale.id,
            )

            self.session.add(movement)

        sale.status = SaleStatus.CANCELLED.value
        sale.cancelled_at = datetime.now(UTC)

        await self.session.flush()

        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale.id)
            .options(selectinload(Sale.items), selectinload(Sale.payments))
        )

        return result.scalar_one()

    async def add_payment(
        self,
        sale_id: int,
        data: SalePaymentCreate,
    ) -> Sale:
        result = await self.session.execute(
            select(Sale).where(Sale.id == sale_id).with_for_update()
        )

        sale = result.scalar_one_or_none()

        if sale is None:
            raise SaleNotFoundError

        if sale.status == SaleStatus.CANCELLED.value:
            raise SalePaymentNotAllowedError

        if sale.payment_status == PaymentStatus.PAID.value:
            raise SaleAlreadyPaidError

        remaining_amount = _money(sale.total - sale.paid_amount)

        amount = _money(data.amount)

        if amount > remaining_amount:
            raise PaymentExceedTotalError

        payment = SalePayment(
            sale_id=sale.id,
            method=data.method.value,
            amount=amount,
        )

        self.session.add(payment)

        sale.paid_amount = _money(sale.paid_amount + amount)

        sale.payment_status = self._calculate_payment_status(
            sale.total,
            sale.paid_amount,
        ).value

        await self.session.flush()

        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale.id)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
            .execution_options(populate_existing=True)
        )

        return result.scalar_one()

    async def get_by_id(self, sale_id: int) -> Sale:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale_id)
            .options(selectinload(Sale.items), selectinload(Sale.payments))
        )

        sale = result.scalar_one_or_none()

        if sale is None:
            raise SaleNotFoundError

        return sale

    async def get_all(self) -> list[Sale]:
        result = await self.session.execute(
            select(Sale)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
            .order_by(
                desc(Sale.created_at),
                desc(Sale.id),
            )
        )

        return list(result.scalars().all())

    async def get_by_customer(self, customer_id: int) -> list[Sale]:
        customer_exists = await self.session.scalar(
            select(Customer.id).where(Customer.id == customer_id)
        )

        if customer_exists is None:
            raise SaleCustomerNotFoundError

        result = await self.session.execute(
            select(Sale)
            .where(Sale.customer_id == customer_id)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
            .order_by(
                desc(Sale.created_at),
                desc(Sale.id),
            )
        )

        return list(result.scalars().all())
