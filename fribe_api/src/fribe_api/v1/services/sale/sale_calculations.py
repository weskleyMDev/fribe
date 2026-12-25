from decimal import ROUND_HALF_UP, Decimal

from fribe_api.v1.core.exceptions.sale import (
    InvalidDiscountTypeError,
    InvalidFixedDiscountError,
)
from fribe_api.v1.enums.sale import DiscountType, PaymentStatus

CENT: Decimal = Decimal("0.01")
ZERO: Decimal = Decimal("0.00")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_discount(
    discount_type: DiscountType,
    fixed_discount: Decimal | None,
    gross_total: Decimal,
) -> tuple[Decimal, Decimal]:
    if discount_type == DiscountType.NONE:
        return ZERO, ZERO

    if discount_type == DiscountType.PERCENT_3:
        return Decimal("3.00"), money(gross_total * Decimal("0.03"))

    if discount_type == DiscountType.PERCENT_5:
        return Decimal("5.00"), money(gross_total * Decimal("0.05"))

    if discount_type == DiscountType.FIXED:
        if (
            fixed_discount is None
            or fixed_discount <= ZERO
            or fixed_discount > gross_total
        ):
            raise InvalidFixedDiscountError
        return fixed_discount, fixed_discount

    raise InvalidDiscountTypeError


def calculate_payment_status(
    total: Decimal, paid_amount: Decimal
) -> PaymentStatus:
    if paid_amount == total:
        return PaymentStatus.PAID

    if paid_amount == ZERO:
        return PaymentStatus.PENDING

    return PaymentStatus.PARTIAL
