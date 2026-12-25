from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError

from .role import RoleResponse


class UserCreate(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    email: EmailStr
    password: SecretStr = Field(min_length=8, max_length=255)
    confirm_password: SecretStr = Field(min_length=8, max_length=255)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str):
        return " ".join(value.split()).title()

    @model_validator(mode="after")
    def validate_password(self):
        if self.password != self.confirm_password:
            raise PydanticCustomError(
                "PASSWORD_MISMATCH", "Passwords do not match"
            )

        return self


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=150)
    email: EmailStr | None = None

    model_config = ConfigDict(str_strip_whitespace=True, str_to_lower=True)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return " ".join(value.split()).title()

    @model_validator(mode="after")
    def validate_fields(self):
        non_nullable_fields = {"name", "email"}
        for field in non_nullable_fields & self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class UserPasswordUpdate(BaseModel):
    old_password: SecretStr = Field(min_length=8, max_length=255)
    new_password: SecretStr = Field(min_length=8, max_length=255)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime
    role: RoleResponse

    model_config = ConfigDict(from_attributes=True)


class UserAuth(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: int = Field(gt=0)
    username: str = Field(min_length=3, max_length=150)
    email: EmailStr
    password_hash: SecretStr = Field(min_length=8, max_length=255)


class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr
    password: SecretStr = Field(min_length=8, max_length=255)
