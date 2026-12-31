from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class CustomerNotFoundError(BaseError):
    """Raised when a customer is not found."""

    def __init__(
        self,
        message: str = "Customer not found",
        error_type: str = "CUSTOMER_NOT_FOUND",
    ) -> None:
        super().__init__(
            message=message,
            error="CUSTOMER_NOT_FOUND",
            error_type=error_type,
            status_code=status.HTTP_404_NOT_FOUND,
        )


class CustomerByIdNotFoundError(CustomerNotFoundError):
    """Raised when a customer with the provided ID is not found."""

    def __init__(self, id: int) -> None:
        super().__init__(
            message=f"Customer with id={id} not found",
            error_type="CUSTOMER_BY_ID_NOT_FOUND",
        )


class CustomerInUseError(BaseError):
    """Raised when a customer is already in use"""

    def __init__(self) -> None:
        super().__init__(
            message="It is no possible to delete a customer that has associated sales",
            status_code=status.HTTP_409_CONFLICT,
            error_type="CUSTOMER_IN_USE",
        )
