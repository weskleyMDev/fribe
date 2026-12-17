from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from fribe_api.v1.core.utils import normalize_name


class CustomerCreate(BaseModel):
    name: str = Field(min_length=3, max_length=150)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return normalize_name(value)


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=150)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Customer name cannot be null")
        return normalize_name(value)


class CustomerResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
