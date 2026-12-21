from pydantic import SecretStr

from fribe_api.v1.core.exceptions.auth import InvalidCredentialsError
from fribe_api.v1.core.exceptions.user import UserByEmailNotFoundError
from fribe_api.v1.core.secutiry import verify_password
from fribe_api.v1.schemas.session import SessionData
from fribe_api.v1.services.session import SessionService
from fribe_api.v1.services.user import UserService


class AuthenticateUser:
    def __init__(
        self, user_service: UserService, session_service: SessionService
    ) -> None:
        self.user_service = user_service
        self.session_service = session_service

    async def authenticate_user(
        self, email: str, password: SecretStr
    ) -> SessionData:
        try:
            user = await self.user_service.get_auth_data_by_email(email)
        except UserByEmailNotFoundError as exc:
            raise InvalidCredentialsError from exc

        if not verify_password(
            password.get_secret_value(), user.password_hash.get_secret_value()
        ):
            raise InvalidCredentialsError

        return await self.session_service.create_session(user.id)
