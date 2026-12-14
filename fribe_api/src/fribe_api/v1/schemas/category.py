from pydantic import BaseModel, ConfigDict, Field, field_validator

from fribe_api.v1.core.utils import normalize_name


class CategoryBase(BaseModel):
    name: str = Field(min_length=3, max_length=80)


class CategoryCreate(CategoryBase):
    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("name")
    @classmethod
    def normalize_name_field(cls, value: str):
        return normalize_name(value)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=80)

    @field_validator("name")
    @classmethod
    def validate_name_field(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Category name cannot be null")
        return normalize_name(value)


class CategoryResponse(CategoryBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
