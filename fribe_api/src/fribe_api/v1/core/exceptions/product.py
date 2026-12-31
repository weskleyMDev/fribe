from fastapi import status

from fribe_api.v1.core.exceptions.base import BaseError


class ProductNotFoundError(BaseError):
    """Raised when a product is not found"""

    def __init__(self) -> None:
        super().__init__(
            message="Product not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="PRODUCT_NOT_FOUND",
        )


class ProductAlreadyExistsError(BaseError):
    """Raised when a product SKU already exists"""

    def __init__(self) -> None:
        super().__init__(
            message="A product with this SKU already exists",
            status_code=status.HTTP_409_CONFLICT,
            error_type="PRODUCT_ALREADY_EXISTS",
        )


class ProductCategoryNotFoundError(BaseError):
    """Raised when a product category is not found"""

    def __init__(self) -> None:
        super().__init__(
            message="Product category not found",
            status_code=status.HTTP_404_NOT_FOUND,
            error_type="PRODUCT_CATEGORY_NOT_FOUND",
        )


class ProductHasStockError(BaseError):
    """Raised when a product has positive stock"""

    def __init__(self) -> None:
        super().__init__(
            message="It is not possible to delete a product with available stock",
            status_code=status.HTTP_409_CONFLICT,
            error_type="PRODUCT_HAS_STOCK",
        )
