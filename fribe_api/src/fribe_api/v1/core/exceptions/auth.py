from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class InvalidSessionIdError(BaseError):
    def __init__(self) -> None:
        super().__init__(
            message="Invalid session ID",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type="INVALID_SESSION_ID",
        )


class AuthenticationError(BaseError):
    def __init__(self) -> None:
        super().__init__(
            message="Not authenticated",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type="NOT_AUTHENTICATED",
        )
