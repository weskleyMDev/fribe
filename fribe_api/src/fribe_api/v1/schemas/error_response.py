from pydantic import BaseModel


class ErrorResponse(BaseModel):
    error: str
    error_type: str
    message: str
    path: str
