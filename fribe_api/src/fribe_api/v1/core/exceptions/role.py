from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class RoleAlreadyExistsError(BaseError):
    """Raised when a role already exists"""

    def __init__(self, name: str) -> None:
        super().__init__(
            message=f"Role {name} already exists",
            status_code=status.HTTP_409_CONFLICT,
            error_type="ROLE_ALREADY_EXISTS",
        )


class RoleNotFoundError(BaseError):
    """Raised when a role is not found"""

    def __init__(self, name: str) -> None:
        super().__init__(
            message=f"Role {name} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="ROLE_NOT_FOUND",
        )
