from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from fribe_api.models.sale import DiscountType, PaymentStatus, SaleStatus

from .sale_item import SaleItemCreate, SaleItemResponse
from .sale_payment import SalePaymentCreate, SalePaymentResponse


class SaleCreate(BaseModel):
    customer_id: int | None = Field(default=None, gt=0)
    discount_type: DiscountType = DiscountType.NONE
    discount_value: Decimal = Field(
        default=Decimal("0.00"), ge=0, max_digits=10, decimal_places=2
    )
    items: list[SaleItemCreate] = Field(min_length=1)
    payments: list[SalePaymentCreate] = Field(
        default_factory=list[SalePaymentCreate]
    )

    @model_validator(mode="after")
    def validate_sale(self):
        product_ids = [item.product_id for item in self.items]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError(
                "A product cannot appear more than once in a sale"
            )

        if self.discount_type == DiscountType.NONE:
            if self.discount_value != Decimal("0.00"):
                raise ValueError(
                    "Discount value must be zero when discount type is NONE"
                )

        elif self.discount_type == DiscountType.PERCENT_3:
            if self.discount_value != Decimal("3.00"):
                raise ValueError("Discount value must be 3 for PERCENT_3")

        elif self.discount_type == DiscountType.PERCENT_5:
            if self.discount_value != Decimal("5.00"):
                raise ValueError("Discount value must be 5 for PERCENT_5")

        elif (
            self.discount_type == DiscountType.FIXED
            and self.discount_value <= 0
        ):
            raise ValueError("Fixed discount must be greater than zero")

        return self


class SaleResponse(BaseModel):
    id: int

    gross_total: Decimal
    discount_type: DiscountType
    discount_value: Decimal
    discount_amount: Decimal
    total: Decimal

    paid_amount: Decimal
    remaining_amount: Decimal

    status: SaleStatus
    payment_status: PaymentStatus

    user_id: int
    customer_id: int | None

    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
    cancelled_at: datetime | None

    items: list[SaleItemResponse]
    payments: list[SalePaymentResponse]

    model_config = ConfigDict(from_attributes=True)
