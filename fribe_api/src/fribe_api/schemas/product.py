from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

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

    model_config = ConfigDict(str_strip_whitespace=True)


class ProductCreate(ProductBase):
    pass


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
    category_id: int | None = Field(default=None, gt=0)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Product sku cannot be null")
        return value

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Product name cannot be null")
        return value

    @field_validator("price")
    @classmethod
    def validate_price(cls, value: int | None) -> int:
        if value is None:
            raise ValueError("Product price cannot be null")
        return value

    @field_validator("cost_price")
    @classmethod
    def validate_cost_price(cls, value: int | None) -> int:
        if value is None:
            raise ValueError("Product cost price cannot be null")
        return value

    @field_validator("minimum_quantity")
    @classmethod
    def validate_minimum_quantity(cls, value: int | None) -> int:
        if value is None:
            raise ValueError("Product minimum quantity cannot be null")
        return value

    @field_validator("category_id")
    @classmethod
    def validate_category_id(cls, value: int | None) -> int:
        if value is None:
            raise ValueError("Product category cannot be null")
        return value


class ProductResponse(ProductBase):
    id: int
    quantity: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


def validate_unit_quantity(
    unit: UnitOfMeasure,
    quantity: Decimal,
) -> None:
    if unit == UnitOfMeasure.UNIT and quantity != quantity.to_integral_value():
        raise ValueError(
            "Products measured in units cannot have fractional quantities."
        )
