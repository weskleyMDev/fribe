from functools import lru_cache
from typing import Annotated, Literal

from fastapi import Depends
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    DATABASE_USER: str
    DATABASE_PASSWORD: SecretStr
    DATABASE_HOST: str
    DATABASE_NAME: str
    DATABASE_PORT: int = Field(ge=1, le=65535)

    REDIS_URL: str

    SESSION_EXPIRE_MINUTES: int = Field(default=60, gt=0)
    SESSION_COOKIE_NAME: str
    SESSION_COOKIE_SECURE: bool = False
    SESSION_COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
    FRONTEND_ORIGIN: str

    ADMIN_NAME: str
    ADMIN_EMAIL: str
    ADMIN_PASSWORD: SecretStr

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    @model_validator(mode="after")
    def validate_cookie_settings(self):
        if (
            self.SESSION_COOKIE_SAMESITE == "none"
            and not self.SESSION_COOKIE_SECURE
        ):
            raise ValueError(
                "SESSION_COOKIE_SECURE must be True "
                "when SESSION_COOKIE_SAMESITE is 'none'"
            )

        return self


@lru_cache
def _get_settings() -> DatabaseSettings:
    return DatabaseSettings()


SettingsDep = Annotated[DatabaseSettings, Depends(_get_settings)]
settings = _get_settings()
