from fribe_api.v1.core.secutiry import create_access_token, verify_password
from fribe_api.v1.database.settings import settings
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

    async def authenticate_user(self, email: str, password: str) -> str:
        user = await self.user_service.get_auth_data_by_email(email)

        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Invalid email or password")

        token, jti = create_access_token(str(user.id))

        await self.session_service.create_session(
            user.id, jti, settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

        return token
