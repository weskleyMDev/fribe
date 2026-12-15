from dataclasses import dataclass
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from fribe_api.v1.models.product import Product


class SaleItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, max_digits=10, decimal_places=3)


class SaleItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    unit_of_measure: str
    quantity: Decimal
    unit_price: Decimal
    subtotal: Decimal

    model_config = ConfigDict(from_attributes=True)


@dataclass(frozen=True, slots=True)
class SaleItemData:
    product: Product
    quantity: Decimal
    unit_price: Decimal
    subtotal: Decimal
