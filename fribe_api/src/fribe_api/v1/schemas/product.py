from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import (
    AliasPath,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from fribe_api.v1.core.utils import (
    normalize_decimal,
    normalize_name,
    normalize_quantity,
    validate_unit_quantity,
)
from fribe_api.v1.enums.product import UnitOfMeasure


class ProductCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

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

    @field_validator("name")
    @classmethod
    def normalize_name_field(cls, value: str) -> str:
        return normalize_name(value)

    @field_validator("minimum_quantity", mode="before")
    @classmethod
    def normalize_quantity_field(cls, value: Any) -> Any:
        if isinstance(value, str):
            return normalize_quantity(value)
        return value

    @field_validator("price", "cost_price", "minimum_quantity", mode="before")
    @classmethod
    def normalize_decimal_fields(cls, value: Any) -> Any:
        if isinstance(value, str):
            return normalize_decimal(value)
        return value

    @model_validator(mode="after")
    def validate_minimum_quantity(self):
        validate_unit_quantity(
            self.unit_of_measure,
            self.minimum_quantity,
        )
        return self


class ProductUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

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

    @field_validator("name")
    @classmethod
    def normalize_name_field(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_name(value)

    @field_validator("price", "cost_price", "minimum_quantity", mode="before")
    @classmethod
    def normalize_decimal_fields(cls, value: Any) -> Any:
        if isinstance(value, str):
            return normalize_decimal(value)
        return value

    @model_validator(mode="after")
    def validate_not_null_fields(self):
        nullable_fields = {"description"}

        for field in self.model_fields_set - nullable_fields:
            if getattr(self, field) is None:
                raise ValueError(f"Product {field} cannot be null")

        return self


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    description: str | None
    minimum_quantity: Decimal
    quantity: Decimal
    cost_price: Decimal
    price: Decimal
    category_id: int
    category: str = Field(validation_alias=AliasPath("category", "name"))
    unit_of_measure: UnitOfMeasure
    created_at: datetime
    updated_at: datetime
