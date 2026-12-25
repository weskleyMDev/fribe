from pydantic import BaseModel


class ErrorResponse(BaseModel):
    error: str
    error_type: str | None
    message: str
    path: str
