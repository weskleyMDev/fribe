from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .role import RoleResponse


class UserCreate(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)

    model_config = ConfigDict(str_strip_whitespace=True)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=150)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=255)

    model_config = ConfigDict(str_strip_whitespace=True)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime
    role: RoleResponse

    model_config = ConfigDict(from_attributes=True)
