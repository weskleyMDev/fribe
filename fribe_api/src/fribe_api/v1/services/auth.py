from fribe_api.v1.core.secutiry import verify_password
from fribe_api.v1.schemas.session import SessionData
from fribe_api.v1.services.session import SessionService
from fribe_api.v1.services.user import UserService


class InvalidCredentialsError(Exception):
    """Raised when user credentials are invalid"""


class AuthenticateUser:
    def __init__(
        self, user_service: UserService, session_service: SessionService
    ) -> None:
        self.user_service = user_service
        self.session_service = session_service

    async def authenticate_user(
        self, email: str, password: str
    ) -> SessionData:
        user = await self.user_service.get_auth_data_by_email(email)

        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Invalid email or password")

        return await self.session_service.create_session(user.id)
