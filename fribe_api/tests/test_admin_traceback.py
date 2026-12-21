import traceback
from unittest.mock import AsyncMock, MagicMock, patch

from pydantic import SecretStr, ValidationError
import pytest

from fribe_api.v1.schemas.user import UserCreate
from fribe_api.v1.services.user import UserService


@pytest.mark.asyncio
async def test_admin_password_does_not_leak_in_traceback():
    password = "SuperSecretPassword123!"

    try:
        UserCreate(
            name="Admin",
            email="invalid-email",
            password=SecretStr(password),
            confirm_password=SecretStr(password),
        )
    except ValidationError as exc:
        traceback_text = "".join(traceback.format_exception(exc))

        assert password not in traceback_text


@pytest.mark.asyncio
async def test_admin_password_does_not_leak_on_creation_error():
    password = "SuperSecretPassword123!"

    repository = MagicMock()
    repository.get_role_id_by_name = AsyncMock(return_value=1)
    repository.get_by_email = AsyncMock(return_value=None)
    repository.set_default_admin = AsyncMock(
        side_effect=RuntimeError("Database connection failed")
    )

    data = UserCreate(
        name="Administrator",
        email="admin@example.com",
        password=SecretStr(password),
        confirm_password=SecretStr(password),
    )

    with patch(
        "fribe_api.v1.services.user.UserRepository",
        return_value=repository,
    ):
        service = UserService(MagicMock())

        with pytest.raises(RuntimeError) as exc_info:
            await service.set_default_admin(data)

    traceback_text = "".join(traceback.format_exception(exc_info.value))

    assert password not in traceback_text

    repository.set_default_admin.assert_awaited_once()


def test_user_create_hides_password():
    password = "SuperSecretPassword123!"

    user = UserCreate(
        name="Administrator",
        email="admin@example.com",
        password=SecretStr(password),
        confirm_password=SecretStr(password),
    )

    assert password not in repr(user)
    assert password not in str(user)

    assert "**********" in repr(user)
