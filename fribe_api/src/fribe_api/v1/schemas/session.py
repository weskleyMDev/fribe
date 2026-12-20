from dataclasses import dataclass
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    session_ref: str
    created_at: datetime
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class SessionData:
    user_id: int
    session_id: str
    session_ref: str
    csrf_token: str
    created_at: str
    expires_at: str


class StoredSessionData(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    user_id: int = Field(gt=0)
    session_id_hash: str = Field(min_length=64, max_length=64)
    session_ref: str
    csrf_token_hash: str = Field(min_length=64, max_length=64)
    created_at: datetime
    expires_at: datetime
