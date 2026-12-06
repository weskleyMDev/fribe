from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from fribe_api.models.product import UnitOfMeasure


class ProductBase(BaseModel):
    sku: str
    name: str
    description: str | None = None
    price: Decimal
    cost_price: Decimal
    minimum_quantity: Decimal
    unit_of_measure: UnitOfMeasure
    category_id: int

class ProductCreate(ProductBase):
    quantity: Decimal

class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: Decimal | None = None
    cost_price: Decimal | None = None
    minimum_quantity: Decimal | None = None
    category_id: str | None = None

class ProductResponse(ProductBase):
    id: int
    quantity: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)