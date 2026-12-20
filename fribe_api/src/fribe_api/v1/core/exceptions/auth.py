from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class InvalidSessionIdError(BaseError):
    """Raised when the session id is invalid"""

    def __init__(self) -> None:
        super().__init__(
            message="Invalid session ID",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type="INVALID_SESSION_ID",
        )


class AuthenticationError(BaseError):
    """Raised when the authentication fails"""

    def __init__(self) -> None:
        super().__init__(
            message="Not authenticated",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type="NOT_AUTHENTICATED",
        )


class InvalidCSRFTokenError(BaseError):
    """Raised when the CSRF token is invalid"""

    def __init__(self) -> None:
        super().__init__(
            message="Invalid CSRF Token",
            status_code=status.HTTP_403_FORBIDDEN,
            error_type="Invalid_CSRF_Token",
        )


class InvalidRequestOriginError(BaseError):
    """Raised when the request origin is invalid"""

    def __init__(self) -> None:
        super().__init__(
            message="Invalid request origin",
            status_code=status.HTTP_403_FORBIDDEN,
            error_type="INVALID_REQUEST_ORIGIN",
        )


class SessionLimitExceededError(BaseError):
    """Raised when the session limit is exceeded"""

    def __init__(self):
        super().__init__(
            message="Maximum number of simultaneous sessions reached",
            status_code=409,
            error_type="SESSION_LIMIT_EXCEEDED",
        )


class InvalidCredentialsError(BaseError):
    """Raised when user credentials are invalid"""

    def __init__(self) -> None:
        super().__init__(
            message="Invalid email or password",
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type="INVALID_CREDENTIALS",
        )
