from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class SaleNotFoundError(BaseError):
    """Raised when a sale is not found."""

    def __init__(
        self,
        message: str = "Sale not found",
        error_type: str = "SALE_NOT_FOUND",
    ) -> None:
        super().__init__(
            message=message,
            error="SALE_NOT_FOUND",
            error_type=error_type,
            status_code=status.HTTP_404_NOT_FOUND,
        )


class SaleByIdNotFoundError(SaleNotFoundError):
    """Raised when a sale with provided id is not found."""

    def __init__(self, id: int) -> None:
        super().__init__(
            message=f"Sale with id={id} not found",
            error_type="SALE_BY_ID_NOT_FOUND",
        )


class SaleByIdempotencyKeyNotFoundError(SaleNotFoundError):
    """Raised when a sale with provided idempotency key is not found."""

    def __init__(self, ik: str) -> None:
        super().__init__(
            message=f"Sale with idempotency_key={ik} not found",
            error_type="SALE_BY_IDEMPOTENCY_KEY_NOT_FOUND",
        )


class SaleProductNotFoundError(BaseError):
    """Raised when a product is not found."""

    def __init__(self, product_id: int) -> None:
        super().__init__(
            message=f"Product {product_id} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="PRODUCT_NOT_FOUND",
        )


class InsufficientSaleStockError(BaseError):
    """Raised when there is insufficient stock for a sale."""

    def __init__(self, name: str) -> None:
        super().__init__(
            message=f"Insufficient stock for product {name}",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="INSUFFICIENT_SALE_STOCK",
        )


class InvalidFixedDiscountError(BaseError):
    """Raised when sale data violates business rules."""

    def __init__(self) -> None:
        super().__init__(
            message="Fixed discount must be greater than zero",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="INVALID_FIXED_DISCOUNT",
        )


class SaleAlreadyCancelledError(BaseError):
    """Raised when attempting to cancel an already cancelled sale."""

    def __init__(self) -> None:
        super().__init__(
            message="Sale has already been cancelled",
            status_code=status.HTTP_409_CONFLICT,
            error_type="SALE_ALREADY_CANCELLED",
        )


class InvalidDiscountTypeError(BaseError):
    """Raised when sale data violates business rules."""

    def __init__(self) -> None:
        super().__init__(
            message="Invalid discount type",
            status_code=status.HTTP_409_CONFLICT,
            error_type="INVALID_DISCOUNT_TYPE",
        )


class PaymentExceedTotalError(BaseError):
    """Raised when sale data violates business rules."""

    def __init__(self) -> None:
        super().__init__(
            message="Payments cannot exceed the sale total",
            status_code=status.HTTP_409_CONFLICT,
            error_type="PAYMENT_EXCEED_TOTAL",
        )


class CustomerRequiredError(BaseError):
    """Raised when sale data violates business rules."""

    def __init__(self) -> None:
        super().__init__(
            message="A customer is required for unpaid or partially paid sales",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="CUSTOMER_REQUIRED",
        )


class SaleAlreadyPaidError(BaseError):
    """Raised when attempting to add payment to a fully paid sale."""

    def __init__(self) -> None:
        super().__init__(
            message="Sale has already been fully paid",
            status_code=status.HTTP_409_CONFLICT,
            error_type="SALE_ALREADY_PAID",
        )


class SalePaymentNotAllowedError(BaseError):
    """Raised when attempting to add payment to a cancelled sale."""

    def __init__(self) -> None:
        super().__init__(
            message="It is not possible to add a payment to a cancelled sale",
            status_code=status.HTTP_409_CONFLICT,
            error_type="PAYMENT_NOT_ALLOWED",
        )


class InvalidPaymentAmountError(BaseError):
    """Raised when payment amount is invalid"""

    def __init__(self) -> None:
        super().__init__(
            message="Invalid payment amount value",
            status_code=status.HTTP_409_CONFLICT,
            error_type="INVALID_PAYMENT_AMOUNT",
        )


class SalePaymentNotFoundError(BaseError):
    """Raised when a sale payment is not found."""

    def __init__(self, payment_id: int) -> None:
        super().__init__(
            message=f"Sale payment with id={payment_id} not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="SALE_PAYMENT_NOT_FOUND",
        )


class SalePaymentAlreadyProcessedError(BaseError):
    """Raised when attempting to process a payment that is not pending."""

    def __init__(self) -> None:
        super().__init__(
            message="Sale payment has already been processed",
            status_code=status.HTTP_409_CONFLICT,
            error_type="SALE_PAYMENT_ALREADY_PROCESSED",
        )
