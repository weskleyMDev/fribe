# from datetime import UTC, datetime
# from decimal import ROUND_HALF_UP, Decimal

# from sqlalchemy.ext.asyncio import AsyncSession

# from fribe_api.v1.core.constants import CENT, ZERO
# from fribe_api.v1.core.exceptions.sale import (
#     CustomerRequiredError,
#     InsufficientSaleStockError,
#     InvalidDiscountTypeError,
#     InvalidFixedDiscountError,
#     PaymentExceedTotalError,
#     SaleAlreadyCancelledError,
#     SaleAlreadyPaidError,
#     SaleCustomerNotFoundError,
#     SaleNotFoundError,
#     SalePaymentNotAllowedError,
#     SaleProductNotFoundError,
# )
# from fribe_api.v1.enums.sale import SaleStatus
# from fribe_api.v1.enums.stock_movement import MovementReason, MovementType
# from fribe_api.v1.models.sale import DiscountType, PaymentStatus, Sale
# from fribe_api.v1.models.sale_item import SaleItem
# from fribe_api.v1.models.sale_payment import SalePayment
# from fribe_api.v1.models.stock_movement import StockMovement
# from fribe_api.v1.repositories.sale import SaleRepository
# from fribe_api.v1.schemas.product import validate_unit_quantity
# from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse
# from fribe_api.v1.schemas.sale_item import SaleItemData
# from fribe_api.v1.schemas.sale_payment import SalePaymentCreate


# def _money(value: Decimal) -> Decimal:
#     return value.quantize(CENT, rounding=ROUND_HALF_UP)


# class SaleService:
#     def __init__(self, session: AsyncSession, user_id: int) -> None:
#         self.repository = SaleRepository(session)
#         self.user_id = user_id

#     @staticmethod
#     def _to_response(sale: Sale) -> SaleResponse:
#         return SaleResponse.model_validate(sale)

#     @staticmethod
#     def _calculate_discount(
#         discount_type: DiscountType,
#         fixed_discount: Decimal | None,
#         gross_total: Decimal,
#     ) -> tuple[Decimal, Decimal]:
#         if discount_type == DiscountType.NONE:
#             return ZERO, ZERO

#         if discount_type == DiscountType.PERCENT_3:
#             discount_value = Decimal("3.00")
#             discount_amount = _money(gross_total * Decimal("0.03"))

#         elif discount_type == DiscountType.PERCENT_5:
#             discount_value = Decimal("5.00")
#             discount_amount = _money(gross_total * Decimal("0.05"))

#         elif discount_type == DiscountType.FIXED:
#             if fixed_discount is None:
#                 raise InvalidFixedDiscountError

#             if fixed_discount <= ZERO or fixed_discount > gross_total:
#                 raise InvalidFixedDiscountError

#             discount_value = fixed_discount
#             discount_amount = fixed_discount

#         else:
#             raise InvalidDiscountTypeError

#         return discount_value, discount_amount

#     @staticmethod
#     def _calculate_payment_status(
#         total: Decimal, paid_amount: Decimal
#     ) -> PaymentStatus:
#         if paid_amount == total:
#             return PaymentStatus.PAID

#         if paid_amount == ZERO:
#             return PaymentStatus.PENDING

#         return PaymentStatus.PARTIAL

#     async def create(self, data: SaleCreate) -> tuple[SaleResponse, bool]:
#         existing_sale = await self.repository.get_by_idempotency_key(
#             str(data.idempotency_key)
#         )

#         if existing_sale is not None:
#             return self._to_response(existing_sale), False

#         if data.customer_id is not None:
#             customer_exists = await self.repository.customer_exists(
#                 data.customer_id
#             )

#             if not customer_exists:
#                 raise SaleCustomerNotFoundError

#         products_ids = sorted(item.product_id for item in data.items)

#         products = await self.repository.get_products_for_update(products_ids)

#         existing_sale = await self.repository.get_by_idempotency_key(
#             str(data.idempotency_key)
#         )

#         if existing_sale is not None:
#             return self._to_response(existing_sale), False

#         products_by_id = {product.id: product for product in products}

#         item_data: list[SaleItemData] = []
#         gross_total = ZERO

#         for item in data.items:
#             product = products_by_id.get(item.product_id)

#             if product is None:
#                 raise SaleProductNotFoundError(item.product_id)

#             validate_unit_quantity(
#                 product.unit_of_measure,
#                 item.quantity,
#             )

#             if product.quantity < item.quantity:
#                 raise InsufficientSaleStockError(product.name)

#             unit_price = product.price
#             subtotal = _money(item.quantity * unit_price)

#             gross_total += subtotal

#             item_data.append(
#                 SaleItemData(
#                     product=product,
#                     quantity=item.quantity,
#                     unit_price=unit_price,
#                     subtotal=subtotal,
#                 )
#             )

#         gross_total = _money(gross_total)

#         discount_value, discount_amount = self._calculate_discount(
#             data.discount_type,
#             data.fixed_discount,
#             gross_total,
#         )

#         total = _money(gross_total - discount_amount)

#         paid_amount = _money(
#             sum(
#                 (payment.amount for payment in data.payments),
#                 ZERO,
#             )
#         )

#         if paid_amount > total:
#             raise PaymentExceedTotalError

#         remaining_amount = total - paid_amount

#         if remaining_amount > ZERO and data.customer_id is None:
#             raise CustomerRequiredError

#         payment_status = self._calculate_payment_status(
#             total,
#             paid_amount,
#         )

#         completed_at = datetime.now(UTC)

#         sale = Sale(
#             idempotency_key=str(data.idempotency_key),
#             gross_total=gross_total,
#             discount_type=data.discount_type.value,
#             discount_value=discount_value,
#             discount_amount=discount_amount,
#             total=total,
#             paid_amount=paid_amount,
#             status=SaleStatus.COMPLETED.value,
#             payment_status=payment_status.value,
#             user_id=self.user_id,
#             customer_id=data.customer_id,
#             completed_at=completed_at,
#         )

#         sale, created = await self.repository.create(sale)

#         if not created:
#             await self.repository.refresh_sale(sale)
#             return self._to_response(sale), False

#         for item in item_data:
#             product = item.product

#             sale_item = SaleItem(
#                 sale_id=sale.id,
#                 product_id=product.id,
#                 product_name=product.name,
#                 unit_of_measure=product.unit_of_measure,
#                 quantity=item.quantity,
#                 unit_price=item.unit_price,
#                 subtotal=item.subtotal,
#             )

#             self.repository.add_item(sale_item)

#             product.quantity -= item.quantity

#             movement = StockMovement(
#                 movement_type=MovementType.EXIT.value,
#                 quantity=item.quantity,
#                 reason=MovementReason.SALE.value,
#                 product_id=product.id,
#                 user_id=self.user_id,
#                 sale_id=sale.id,
#             )

#             self.repository.add_stock_movement(movement)

#         for payment in data.payments:
#             sale_payment = SalePayment(
#                 sale_id=sale.id,
#                 method=payment.method.value,
#                 amount=payment.amount,
#             )

#             self.repository.add_payment(sale_payment)

#         await self.repository.flush()

#         await self.repository.refresh_sale(sale)

#         return self._to_response(sale), True

#     async def cancel(self, sale_id: int) -> SaleResponse:
#         sale = await self.repository.get_by_id_for_update(sale_id)

#         if sale is None:
#             raise SaleNotFoundError

#         if sale.status == SaleStatus.CANCELLED.value:
#             raise SaleAlreadyCancelledError

#         sale_items = await self.repository.get_sale_items(sale_id)

#         product_ids = sorted(item.product_id for item in sale_items)

#         products = await self.repository.get_products_for_update(product_ids)

#         products_by_id = {product.id: product for product in products}

#         for item in sale_items:
#             if item.product_id not in products_by_id:
#                 raise SaleProductNotFoundError(item.product_id)

#         for item in sale_items:
#             product = products_by_id[item.product_id]

#             product.quantity += item.quantity

#             movement = StockMovement(
#                 movement_type=MovementType.ENTRY.value,
#                 quantity=item.quantity,
#                 reason=MovementReason.SALE_CANCELLATION.value,
#                 product_id=product.id,
#                 user_id=self.user_id,
#                 sale_id=sale.id,
#             )

#             self.repository.add_stock_movement(movement)

#         sale.status = SaleStatus.CANCELLED.value
#         sale.cancelled_at = datetime.now(UTC)

#         await self.repository.flush()

#         await self.repository.refresh_sale(sale)

#         return self._to_response(sale)

#     async def add_payment(
#         self, sale_id: int, data: SalePaymentCreate
#     ) -> SaleResponse:
#         sale = await self.repository.get_by_id_for_update(sale_id)

#         if sale is None:
#             raise SaleNotFoundError

#         if sale.status == SaleStatus.CANCELLED.value:
#             raise SalePaymentNotAllowedError

#         if sale.payment_status == PaymentStatus.PAID.value:
#             raise SaleAlreadyPaidError

#         remaining_amount = _money(sale.total - sale.paid_amount)

#         amount = _money(data.amount)

#         if amount > remaining_amount:
#             raise PaymentExceedTotalError

#         payment = SalePayment(
#             sale_id=sale.id,
#             method=data.method.value,
#             amount=amount,
#         )

#         self.repository.add_payment(payment)

#         sale.paid_amount = _money(sale.paid_amount + amount)

#         sale.payment_status = self._calculate_payment_status(
#             sale.total, sale.paid_amount
#         ).value

#         await self.repository.flush()

#         await self.repository.refresh_sale(sale)

#         return self._to_response(sale)

#     async def get_by_id(self, sale_id: int) -> SaleResponse:
#         sale = await self.repository.get_by_id(sale_id)

#         if sale is None:
#             raise SaleNotFoundError

#         return self._to_response(sale)

#     async def get_all(self, skip: int) -> list[SaleResponse]:
#         sales = await self.repository.get_all(skip)

#         return [self._to_response(sale) for sale in sales]

#     async def get_by_customer(
#         self, customer_id: int, skip: int
#     ) -> list[SaleResponse]:
#         if not await self.repository.customer_exists(customer_id):
#             raise SaleCustomerNotFoundError

#         sales = await self.repository.get_by_customer(customer_id, skip)

#         return [self._to_response(sale) for sale in sales]
