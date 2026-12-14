from .base import BaseError


class UserByIdNotFoundError(BaseError):
    """Raised when a user with id provided id is not found"""

    def __init__(self, user_id: int) -> None:
        super().__init__(
            message=f"User with id={user_id} not found",
            status_code=404,
            error_type="USER_NOT_FOUND",
        )


class UserByEmailNotFoundError(BaseError):
    """Raised when a user with provided email is not found"""

    def __init__(self, user_email: str) -> None:
        super().__init__(
            message=f"User with email={user_email} not found",
            status_code=404,
            error_type="USER_NOT_FOUND",
        )


class UserAlreadyExistsError(BaseError):
    """Raised when a user already exists"""

    def __init__(self) -> None:
        super().__init__(
            message="This user already exists",
            status_code=409,
            error_type="USER_ALREADY_EXISTS",
        )


class InvalidCurrentPasswordError(BaseError):
    """Raised when the current password is incorrect"""

    def __init__(self) -> None:
        super().__init__(
            message="Current password mismatch",
            status_code=409,
            error_type="PASSWORD_MISMATCH",
        )


class UserInUseError(BaseError):
    """Raised when a user cannot be deleted"""

    def __init__(self) -> None:
        super().__init__(
            message="This user has records associated",
            status_code=409,
            error_type="USER_IN_USE",
        )


class AdminRoleNotFoundError(BaseError):
    """Raised when the admin role does not exist"""

    def __init__(self) -> None:
        super().__init__(
            message="Admin role not found",
            status_code=404,
            error_type="ADMIN_ROLE_NOT_FOUND",
        )


class UserRoleNotFoundError(BaseError):
    """Raised when the user role does not exist"""

    def __init__(self) -> None:
        super().__init__(
            message="User role not found",
            status_code=404,
            error_type="USER_ROLE_NOT_FOUND",
        )


class CannotDeleteAdminError(BaseError):
    """Raised when someone attempts to remove an administrator user"""

    def __init__(self) -> None:
        super().__init__(
            message="The administrator account cannot be deleted",
            status_code=409,
            error_type="CANNOT_DELETE_ADMIN",
        )
