from dataclasses import asdict
from datetime import UTC, datetime, timedelta
import json
from typing import Any

from redis.asyncio import Redis

from fribe_api.v1.core.redis_scripts import (
    CREATE_SESSION_SCRIPT,
    LIST_SESSIONS_SCRIPT,
    REVOKE_ALL_SESSIONS_SCRIPT,
    REVOKE_SESSION_SCRIPT,
)
from fribe_api.v1.core.secutiry import create_session_id
from fribe_api.v1.database.settings import settings
from fribe_api.v1.schemas.session import SessionData


class SessionLimitExceededError(Exception):
    """Raised when the user exceeds the simultaneous session limit."""


class SessionService:
    MAX_SESSIONS = 3

    def __init__(self, redis: Redis):
        self.redis = redis

    async def create_session(
        self,
        user_id: int,
    ) -> SessionData:

        session_id = create_session_id()

        now = datetime.now(UTC)
        expires_at = now + timedelta(minutes=settings.SESSION_EXPIRE_MINUTES)
        expire_in = settings.SESSION_EXPIRE_MINUTES * 60

        session_data = SessionData(
            user_id=user_id,
            session_id=session_id,
            created_at=now.isoformat(),
            expires_at=expires_at.isoformat(),
        )

        result = await self.redis.eval(
            CREATE_SESSION_SCRIPT,
            2,
            f"user_sessions:{user_id}",
            f"session:{session_id}",
            session_id,
            json.dumps(asdict(session_data)),
            expire_in,
            self.MAX_SESSIONS,
        )

        if result == 0:
            raise SessionLimitExceededError(
                "Maximum number of simultaneous sessions reached"
            )

        return session_data

    async def get_session(self, session_id: str) -> SessionData | None:
        session_data = await self.redis.get(f"session:{session_id}")

        if session_data is None:
            return None

        try:
            session = json.loads(session_data)

            if not isinstance(session, dict):
                return None

            if session.get('session_id') != session_id:
                return None

            return SessionData(**session)

        except (json.JSONDecodeError, TypeError, KeyError):
            return None

    async def is_session_active(self, user_id: int, session_id: str) -> bool:
        session = await self.get_session(session_id)

        if session is None or session.user_id != user_id:
            return False
        try:
            expires_at = datetime.fromisoformat(session.expires_at)
        except (ValueError, TypeError):
            return False

        if expires_at.tzinfo is None or expires_at.utcoffset() is None:
            return False

        return datetime.now(UTC) < expires_at

    async def revoke_session(self, user_id: int, session_id: str) -> bool:
        result = await self.redis.eval(
            REVOKE_SESSION_SCRIPT,
            2,
            f"user_sessions:{user_id}",
            f"session:{session_id}",
            session_id,
            user_id,
        )

        return result == 1

    async def revoke_all_sessions(self, user_id: int) -> int:
        result = await self.redis.eval(
            REVOKE_ALL_SESSIONS_SCRIPT,
            1,
            f"user_sessions:{user_id}",
            user_id,
        )

        return int(result)

    async def list_active_sessions(
        self,
        user_id: int,
    ) -> list[SessionData]:
        result = await self.redis.eval(
            LIST_SESSIONS_SCRIPT,
            1,
            f"user_sessions:{user_id}",
            user_id,
        )

        sessions: list[SessionData] = []

        for session_data in result:
            try:
                data = json.loads(session_data)

                if not isinstance(data, dict):
                    continue

                sessions.append(SessionData(**session_data))

            except (json.JSONDecodeError, TypeError):
                continue

        return sessions
