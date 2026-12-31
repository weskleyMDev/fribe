from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.customer import CustomerByIdNotFoundError
from fribe_api.v1.core.exceptions.sale import (
    CustomerRequiredError,
    InsufficientSaleStockError,
    InvalidPaymentAmountError,
    PaymentExceedTotalError,
    SaleAlreadyCancelledError,
    SaleAlreadyPaidError,
    SaleByIdNotFoundError,
    SaleNotFoundError,
    SalePaymentAlreadyProcessedError,
    SalePaymentNotAllowedError,
    SalePaymentNotFoundError,
    SaleProductNotFoundError,
)
from fribe_api.v1.core.utils import validate_unit_quantity
from fribe_api.v1.enums.sale import PaymentStatus, SaleStatus
from fribe_api.v1.enums.sale_payment_status import SalePaymentStatus
from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
from fribe_api.v1.models import Product
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.models.stock_movement import StockMovement
from fribe_api.v1.repositories.customer import CustomerRepository
from fribe_api.v1.repositories.sale.sale_command import SaleCommandRepository
from fribe_api.v1.repositories.sale.sale_query import SaleQueryRepository
from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse, SaleTotals
from fribe_api.v1.schemas.sale_item import SaleItemCreate, SaleItemData
from fribe_api.v1.schemas.sale_payment import SalePaymentCreate
from fribe_api.v1.services.sale.sale_calculations import (
    ZERO,
    calculate_discount,
    calculate_payment_status,
    money,
)


class SaleCommandService:
    def __init__(self, session: AsyncSession, user_id: int) -> None:
        self.command_repository = SaleCommandRepository(session)
        self.query_repository = SaleQueryRepository(session)
        self.customer_repository = CustomerRepository(session)
        self.user_id = user_id

    async def create(
        self,
        data: SaleCreate,
    ) -> tuple[SaleResponse, bool]:

        existing_sale = await self._find_existing_sale(data)

        if existing_sale is not None:
            return self._to_response(existing_sale), False

        await self._validate_customer(data.customer_id)

        products = await self._get_products_for_sale(data.items)

        item_data, gross_total = self._prepare_sale_items(
            data.items,
            products,
        )

        sale_totals = self._calculate_sale_totals(
            data,
            gross_total,
        )

        self._validate_payments(data, sale_totals.total)

        sale = self._build_sale(data, sale_totals)

        sale, created = await self.command_repository.create(sale)

        if not created:
            existing_sale = await self._get_response_sale(sale.id)
            return self._to_response(existing_sale), False

        self._register_sale_items(
            sale.id,
            item_data,
        )

        self._register_payments(
            sale.id,
            data.payments,
        )

        await self.command_repository.flush()

        sale = await self._get_response_sale(sale.id)

        return self._to_response(sale), True

    async def cancel(self, sale_id: int) -> SaleResponse:
        sale = await self._get_sale_for_cancellation(sale_id)

        sale_items = await self._get_sale_items_for_cancellation(sale_id)

        products = await self._get_products_for_cancellation(sale_items)

        self._restore_stock(sale, sale_items, products)

        self._mark_sale_as_cancelled(sale)

        await self.command_repository.flush()

        sale = await self._get_response_sale(sale.id)

        return self._to_response(sale)

    async def add_payment(
        self,
        sale_id: int,
        data: SalePaymentCreate,
    ) -> SaleResponse:

        sale = await self._get_sale_for_payment(sale_id)

        amount = await self._validate_payment_amount(sale, data)

        self._register_payment(sale.id, data, amount)

        await self.command_repository.flush()

        sale = await self._get_response_sale(sale.id)

        return self._to_response(sale)

    # ========== GENERAL METHODS ========== #
    @staticmethod
    def _to_response(sale: Sale) -> SaleResponse:
        return SaleResponse.model_validate(sale)

    async def _get_response_sale(self, sale_id: int) -> Sale:
        sale = await self.query_repository.get_by_id(
            sale_id=sale_id, user_id=self.user_id
        )

        if sale is None:
            raise SaleByIdNotFoundError(sale_id)

        return sale

    # ========== CREATE METHODS ========== #
    async def _find_existing_sale(self, data: SaleCreate) -> Sale | None:
        return await self.query_repository.get_by_idempotency_key(
            str(data.idempotency_key), self.user_id
        )

    async def _validate_customer(self, customer_id: int | None) -> None:
        if customer_id is None:
            return

        customer = await self.customer_repository.get_by_id(customer_id)

        if customer is None:
            raise CustomerByIdNotFoundError(customer_id)

    async def _get_products_for_sale(
        self, items: list[SaleItemCreate]
    ) -> list[Product]:
        product_ids = [item.product_id for item in items]

        return await self.command_repository.get_products_for_update(
            product_ids
        )

    def _prepare_sale_items(
        self, items: list[SaleItemCreate], products: list[Product]
    ) -> tuple[list[SaleItemData], Decimal]:
        product_by_id = {product.id: product for product in products}

        item_data: list[SaleItemData] = []
        gross_total = ZERO

        for item in items:
            product = product_by_id.get(item.product_id)

            if product is None:
                raise SaleProductNotFoundError(item.product_id)

            validate_unit_quantity(product.unit_of_measure, item.quantity)

            if product.quantity < item.quantity:
                raise InsufficientSaleStockError(product.name)

            unit_price = product.price
            subtotal = money(item.quantity * unit_price)

            gross_total += subtotal

            item_data.append(
                SaleItemData(
                    product=product,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    subtotal=subtotal,
                )
            )

        return item_data, money(gross_total)

    def _calculate_sale_totals(
        self, data: SaleCreate, gross_total: Decimal
    ) -> SaleTotals:
        discount_value, discount_amount = calculate_discount(
            data.discount_type, data.fixed_discount, gross_total
        )

        return SaleTotals(
            gross_total=gross_total,
            discount_value=discount_value,
            discount_amount=discount_amount,
            total=money(gross_total - discount_amount),
        )

    def _validate_payments(self, data: SaleCreate, total: Decimal) -> None:
        pending_amount = money(
            sum((payment.amount for payment in data.payments), ZERO)
        )

        if pending_amount > total:
            raise PaymentExceedTotalError

        if total > ZERO and data.customer_id is None:
            raise CustomerRequiredError

    def _build_sale(self, data: SaleCreate, totals: SaleTotals) -> Sale:
        return Sale(
            idempotency_key=str(data.idempotency_key),
            gross_total=totals.gross_total,
            discount_type=data.discount_type.value,
            discount_value=totals.discount_value,
            discount_amount=totals.discount_amount,
            total=totals.total,
            paid_amount=ZERO,
            status=SaleStatus.COMPLETED.value,
            payment_status=PaymentStatus.PENDING.value,
            user_id=self.user_id,
            customer_id=data.customer_id,
            completed_at=datetime.now(UTC),
        )

    def _register_sale_items(
        self,
        sale_id: int,
        items: list[SaleItemData],
    ) -> None:

        for item in items:
            product = item.product

            sale_item = SaleItem(
                sale_id=sale_id,
                product_id=product.id,
                product_name=product.name,
                unit_of_measure=product.unit_of_measure,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal,
            )

            self.command_repository.add_item(sale_item)

            product.quantity -= item.quantity

            movement = StockMovement(
                movement_type=MovementType.EXIT.value,
                quantity=item.quantity,
                reason=MovementReason.SALE.value,
                product_id=product.id,
                product_name=product.name,
                user_id=self.user_id,
                sale_id=sale_id,
            )

            self.command_repository.add_stock_movement(movement)

    def _register_payments(
        self,
        sale_id: int,
        payments: list[SalePaymentCreate],
    ) -> None:
        for payment in payments:
            self._register_payment(
                sale_id,
                payment,
                money(payment.amount),
            )

    # ========== CANCEL METHODS ========== #
    async def _get_sale_for_cancellation(self, sale_id: int) -> Sale:
        sale = await self.command_repository.get_by_id_for_update(
            sale_id, self.user_id
        )

        if sale is None:
            raise SaleByIdNotFoundError(sale_id)

        if sale.status == SaleStatus.CANCELLED.value:
            raise SaleAlreadyCancelledError

        return sale

    async def _get_sale_items_for_cancellation(
        self, sale_id: int
    ) -> list[SaleItem]:
        return await self.command_repository.get_sale_items(sale_id)

    async def _get_products_for_cancellation(
        self,
        sale_items: list[SaleItem],
    ) -> list[Product]:
        product_ids = [
            item.product_id
            for item in sale_items
            if item.product_id is not None
        ]

        return await self.command_repository.get_products_for_update(
            product_ids
        )

    def _restore_stock(
        self,
        sale: Sale,
        sale_items: list[SaleItem],
        products: list[Product],
    ) -> None:
        products_by_id = {product.id: product for product in products}

        for item in sale_items:
            if item.product_id is None:
                continue

            product = products_by_id.get(item.product_id)

            if product is None:
                continue

            product.quantity += item.quantity

            movement = StockMovement(
                movement_type=MovementType.ENTRY.value,
                product_name=item.product_name,
                quantity=item.quantity,
                reason=MovementReason.SALE_CANCELLATION.value,
                product_id=product.id,
                user_id=self.user_id,
                sale_id=sale.id,
            )

            self.command_repository.add_stock_movement(movement)

    @staticmethod
    def _mark_sale_as_cancelled(sale: Sale) -> None:
        sale.status = SaleStatus.CANCELLED.value
        sale.cancelled_at = datetime.now(UTC)

    # ========== PAYMENT METHODS ========== #
    async def _get_sale_for_payment(self, sale_id: int) -> Sale:
        sale = await self.command_repository.get_by_id_for_update(
            sale_id=sale_id,
            user_id=self.user_id,
        )

        if sale is None:
            raise SaleByIdNotFoundError(sale_id)

        if sale.status == SaleStatus.CANCELLED.value:
            raise SalePaymentNotAllowedError

        if sale.payment_status == PaymentStatus.PAID.value:
            raise SaleAlreadyPaidError

        return sale

    async def _validate_payment_amount(
        self,
        sale: Sale,
        data: SalePaymentCreate,
    ) -> Decimal:
        reserved_amount = (
            await self.command_repository.get_reserved_payment_amount(sale.id)
        )

        available_amount = money(sale.total - reserved_amount)
        amount = money(data.amount)

        if amount <= ZERO:
            raise InvalidPaymentAmountError

        if amount > available_amount:
            raise PaymentExceedTotalError

        return amount

    async def confirm_payment(
        self,
        payment_id: int,
    ) -> SaleResponse:

        payment = await self.command_repository.get_payment_with_sale(
            payment_id
        )

        if payment is None:
            raise SalePaymentNotFoundError(payment_id)

        sale = await self.command_repository.get_by_id_for_admin_update(
            payment.sale_id
        )

        if sale is None:
            raise SaleByIdNotFoundError(payment.sale_id)

        payment = await self.command_repository.get_payment_by_id(
            payment_id=payment_id,
            sale_id=sale.id,
        )

        if payment is None:
            raise SalePaymentNotFoundError(payment_id)

        if sale.status == SaleStatus.CANCELLED.value:
            raise SalePaymentNotAllowedError

        if payment.status != SalePaymentStatus.PENDING.value:
            raise SalePaymentAlreadyProcessedError

        payment.status = SalePaymentStatus.CONFIRMED.value
        payment.confirmed_at = datetime.now(UTC)
        payment.confirmed_by_user_id = self.user_id

        sale.paid_amount = money(sale.paid_amount + payment.amount)

        sale.payment_status = calculate_payment_status(
            sale.total,
            sale.paid_amount,
        ).value

        await self.command_repository.flush()

        sale = await self.query_repository.get_by_id_for_admin(sale.id)

        if sale is None:
            raise SaleNotFoundError

        return self._to_response(sale)

    def _register_payment(
        self,
        sale_id: int,
        data: SalePaymentCreate,
        amount: Decimal,
    ) -> None:
        payment = SalePayment(
            sale_id=sale_id,
            method=data.method.value,
            amount=amount,
        )

        self.command_repository.add_payment(payment)
