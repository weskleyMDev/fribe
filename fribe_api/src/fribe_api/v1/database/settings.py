from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    DATABASE_USER: str
    DATABASE_PASSWORD: str
    DATABASE_HOST: str
    DATABASE_NAME: str
    DATABASE_PORT: int = Field(ge=1, le=65535)

    REDIS_URL: str

    # JWT_SECRET_KEY: SecretStr
    # JWT_ALGORITHM: str = "HS256"
    # JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, gt=0)
    SESSION_EXPIRE_MINUTES: int = Field(default=60, gt=0)
    SESSION_COOKIE_NAME: str = "session_id"

    ADMIN_NAME: str
    ADMIN_EMAIL: str
    ADMIN_PASSWORD: str

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = DatabaseSettings()  # type: ignore[argument-list]
