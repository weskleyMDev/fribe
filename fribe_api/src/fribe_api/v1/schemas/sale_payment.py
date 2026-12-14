from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from fribe_api.v1.enums.sale_payment import PaymentMethod


class SalePaymentCreate(BaseModel):
    method: PaymentMethod
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class SalePaymentResponse(BaseModel):
    id: int
    method: PaymentMethod
    amount: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
