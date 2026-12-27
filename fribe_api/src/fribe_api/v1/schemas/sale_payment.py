from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from fribe_api.v1.enums.sale_payment import PaymentMethod
from fribe_api.v1.enums.sale_payment_status import SalePaymentStatus


class SalePaymentCreate(BaseModel):
    method: PaymentMethod
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class SalePaymentResponse(BaseModel):
    id: int
    method: PaymentMethod
    amount: Decimal
    status: SalePaymentStatus
    created_at: datetime
    confirmed_at: datetime | None = None
    confirmed_by_user_id: int | None = None

    model_config = ConfigDict(from_attributes=True)
