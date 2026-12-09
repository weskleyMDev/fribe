from pydantic import BaseModel, ConfigDict, Field, field_validator


class CategoryBase(BaseModel):
    name: str = Field(min_length=3, max_length=80)

    @field_validator("name")
    @classmethod
    def normalize_str(cls, value: str):
        return " ".join(value.split()).lower()


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=80)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Category name cannot be null")
        return " ".join(value.split()).lower()


class CategoryResponse(CategoryBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
