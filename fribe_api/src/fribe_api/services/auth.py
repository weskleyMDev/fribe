from fribe_api.api.dependencies import UserServiceDep
from fribe_api.core.secutiry import create_access_token, verify_password


class InvalidCredentialsError(Exception):
    """Raised when user credentials are invalid"""


class AuthenticateUser:
    def __init__(self, user_service: UserServiceDep) -> None:
        self.user_service = user_service

    async def authenticate_user(self, email: str, password: str) -> str:
        user = await self.user_service.get_by_email(email)

        if not verify_password(password, user.password):
            raise InvalidCredentialsError("Invalid email or password")

        return create_access_token(str(user.id))
