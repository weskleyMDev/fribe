from enum import StrEnum


class SaleStatus(StrEnum):
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"


class DiscountType(StrEnum):
    NONE = "none"
    PERCENT_3 = "percent_3"
    PERCENT_5 = "percent_5"
    FIXED = "fixed"
