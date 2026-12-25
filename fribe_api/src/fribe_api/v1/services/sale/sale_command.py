from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.sale import (
    CustomerRequiredError,
    InsufficientSaleStockError,
    PaymentExceedTotalError,
    SaleCustomerNotFoundError,
    SaleNotFoundError,
    SaleProductNotFoundError,
)
from fribe_api.v1.core.utils import validate_unit_quantity
from fribe_api.v1.enums.sale import SaleStatus
from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
from fribe_api.v1.models import Product
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.models.stock_movement import StockMovement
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

        paid_amount = self._validate_payments(
            data,
            sale_totals.total,
        )

        sale = self._build_sale(data, sale_totals, paid_amount)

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

    @staticmethod
    def _to_response(sale: Sale) -> SaleResponse:
        return SaleResponse.model_validate(sale)

    async def _get_response_sale(self, sale_id: int) -> Sale:
        sale = await self.query_repository.get_by_id(
            sale_id=sale_id, user_id=self.user_id
        )

        if sale is None:
            raise SaleNotFoundError

        return sale

    async def _find_existing_sale(self, data: SaleCreate) -> Sale | None:
        return await self.query_repository.get_by_idempotency_key(
            str(data.idempotency_key), self.user_id
        )

    async def _validate_customer(self, customer_id: int | None) -> None:
        if customer_id is None:
            return

        customer_exists = await self.query_repository.customer_existis(
            customer_id
        )

        if not customer_exists:
            raise SaleCustomerNotFoundError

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

    def _validate_payments(self, data: SaleCreate, total: Decimal) -> Decimal:
        paid_amount = money(
            sum((payment.amount for payment in data.payments), ZERO)
        )

        if paid_amount > total:
            raise PaymentExceedTotalError

        if total - paid_amount > ZERO and data.customer_id is None:
            raise CustomerRequiredError

        return paid_amount

    def _build_sale(
        self, data: SaleCreate, totals: SaleTotals, paid_amount: Decimal
    ) -> Sale:
        payment_status = calculate_payment_status(totals.total, paid_amount)

        return Sale(
            idempotency_key=str(data.idempotency_key),
            gross_total=totals.gross_total,
            discount_type=data.discount_type.value,
            discount_value=totals.discount_value,
            discount_amount=totals.discount_amount,
            total=totals.total,
            paid_amount=paid_amount,
            status=SaleStatus.COMPLETED.value,
            payment_status=payment_status.value,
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
            sale_payment = SalePayment(
                sale_id=sale_id,
                method=payment.method.value,
                amount=payment.amount,
            )

            self.command_repository.add_payment(sale_payment)
