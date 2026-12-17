from pydantic import BaseModel, ConfigDict, Field, field_validator

from fribe_api.v1.core.utils import normalize_name


class CategoryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=3, max_length=80)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str):
        return normalize_name(value)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=80)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Category name cannot be null")
        return normalize_name(value)


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
