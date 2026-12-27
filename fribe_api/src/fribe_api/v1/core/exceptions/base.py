from fastapi import status


class BaseError(Exception):
    def __init__(
        self,
        message: str = "Api base error",
        error: str = "BASE_ERROR",
        error_type: str = "BASE_ERROR_TYPE",
        status_code: int = status.HTTP_400_BAD_REQUEST,
    ) -> None:
        self.message = message
        self.error = error
        self.error_type = error_type
        self.status_code = status_code

        super().__init__(message)
