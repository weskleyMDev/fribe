from dataclasses import dataclass
from datetime import datetime

from pydantic import BaseModel, ConfigDict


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


@dataclass(frozen=True, slots=True)
class StoredSessionData:
    user_id: int
    session_id_hash: str
    session_ref: str
    csrf_token_hash: str
    created_at: str
    expires_at: str
