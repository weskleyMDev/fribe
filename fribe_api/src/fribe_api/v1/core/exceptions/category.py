from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class CategoryNotFoundError(BaseError):
    """Raised when a category is not found"""

    def __init__(self) -> None:
        super().__init__(
            message="Category not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="CATEGORY_NOT_FOUND",
        )


class CategoryAlreadyExistsError(BaseError):
    """Raised when a category already exists"""

    def __init__(self) -> None:
        super().__init__(
            message="A category with this name already exists",
            status_code=status.HTTP_409_CONFLICT,
            error_type="CATEGORY_ALREADY_EXISTS",
        )


class CategoryInUseError(BaseError):
    """Raised when a category is already in use"""

    def __init__(self) -> None:
        super().__init__(
            message="It is not possible to delete a category that has associated products.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="CATEGORY_IN_USE",
        )
