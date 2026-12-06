from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from fribe_api.models.product import UnitOfMeasure


class ProductBase(BaseModel):
    sku: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=255)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    cost_price: Decimal = Field(
        default=Decimal("0.00"), ge=0, max_digits=10, decimal_places=2
    )
    minimum_quantity: Decimal = Field(
        default=Decimal("0.000"), ge=0, max_digits=10, decimal_places=3
    )
    unit_of_measure: UnitOfMeasure
    category_id: int = Field(gt=0)


class ProductCreate(ProductBase):
    quantity: Decimal = Field(ge=0)


class ProductUpdate(BaseModel):
    sku: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=255)
    price: Decimal | None = Field(
        default=None, ge=0, max_digits=10, decimal_places=2
    )
    cost_price: Decimal | None = Field(
        default=None, ge=0, max_digits=10, decimal_places=2
    )
    minimum_quantity: Decimal | None = Field(
        default=None, ge=0, max_digits=10, decimal_places=3
    )
    category_id: str | None = Field(default=None, gt=0)


class ProductResponse(ProductBase):
    id: int
    quantity: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
