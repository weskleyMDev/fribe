from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from .role import RoleResponse


class UserCreate(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)

    model_config = ConfigDict(str_strip_whitespace=True)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=150)
    email: EmailStr | None = None

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("name", "email")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("User fields cannot be null")
        return value


class UserPasswordUpdate(BaseModel):
    old_password: str = Field(min_length=8, max_length=255)
    new_password: str = Field(min_length=8, max_length=255)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime
    role: RoleResponse

    model_config = ConfigDict(from_attributes=True)
