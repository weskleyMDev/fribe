import base64
import binascii
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import json
from uuid import UUID

from pydantic import (
    AliasPath,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError

from fribe_api.v1.enums.sale import SaleStatus
from fribe_api.v1.models.sale import DiscountType, PaymentStatus, Sale

from .sale_item import SaleItemCreate, SaleItemResponse
from .sale_payment import SalePaymentCreate, SalePaymentResponse


class SaleCreate(BaseModel):
    idempotency_key: UUID
    customer_id: int | None = Field(default=None, gt=0)
    discount_type: DiscountType = DiscountType.NONE
    fixed_discount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    items: list[SaleItemCreate] = Field(min_length=1)
    payments: list[SalePaymentCreate] = Field(default_factory=list)  # type: ignore

    @model_validator(mode="after")
    def validate_sale(self):
        product_ids = [item.product_id for item in self.items]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError(
                "A product cannot appear more than once in a sale"
            )

        if self.discount_type == DiscountType.FIXED:
            if self.fixed_discount is None:
                raise ValueError("Fixed discount value is required")
        elif self.fixed_discount is not None:
            raise ValueError(
                "Fixed discount must only be provided for FIXED discount type"
            )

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

    seller_name: str = Field(validation_alias=AliasPath("user", "name"))
    customer_name: str | None = Field(
        default=None, validation_alias=AliasPath("customer", "name")
    )

    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None
    cancelled_at: datetime | None

    items: list[SaleItemResponse]
    payments: list[SalePaymentResponse]

    model_config = ConfigDict(from_attributes=True)


@dataclass(frozen=True, slots=True)
class SaleCursor:
    created_at: datetime
    id: int

    def encode(self) -> str:
        data: dict[str, str | int] = {
            "created_at": self.created_at.isoformat(),
            "id": self.id,
        }

        encoded = json.dumps(data).encode("utf-8")

        return base64.urlsafe_b64encode(encoded).decode("utf-8")

    @classmethod
    def decode(cls, value: str) -> "SaleCursor":
        decoded = base64.urlsafe_b64decode(value.encode("utf-8"))

        data = json.loads(decoded)

        return cls(
            created_at=datetime.fromisoformat(data["created_at"]),
            id=data["id"],
        )


@dataclass(frozen=True, slots=True)
class SaleRepositoryPage:
    items: list[Sale]
    next_cursor: SaleCursor | None
    has_more: bool


class SalePage(BaseModel):
    items: list[SaleResponse]
    next_cursor: str | None = None
    has_more: bool


class SalePageFilters(BaseModel):
    customer_id: int | None = None
    payment_status: str | None = None
    status: str | None = None
    cancelled: bool | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None


class SalePageQuery(SalePageFilters):
    cursor: str | None = None
    limit: int = Field(default=10, ge=1, le=100)

    @field_validator("cursor")
    @classmethod
    def validate_cursor(cls, value: str | None) -> str | None:
        if value is None:
            return value

        try:
            SaleCursor.decode(value)
        except (ValueError, binascii.Error) as err:
            raise PydanticCustomError(
                "INVALID_CURSOR",
                "Invalid pagination cursor",
            ) from err

        return value


@dataclass(frozen=True, slots=True)
class SaleTotals:
    gross_total: Decimal
    discount_value: Decimal
    discount_amount: Decimal
    total: Decimal
