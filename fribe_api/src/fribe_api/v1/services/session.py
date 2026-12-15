from datetime import UTC, datetime, timedelta
import json
from typing import Any

from redis.asyncio import Redis

from fribe_api.v1.core.constants import (
    CREATE_SESSION_SCRIPT,
    LIST_SESSIONS_SCRIPT,
    REVOKE_ALL_SESSIONS_SCRIPT,
    REVOKE_SESSION_SCRIPT,
)


class SessionLimitExceededError(Exception):
    """Raised when the user exceeds the simultaneous session limit."""


class SessionService:
    MAX_SESSIONS = 3

    def __init__(self, redis: Redis):
        self.redis = redis

    async def create_session(
        self,
        user_id: int,
        jti: str,
        expires_in: int,
    ) -> None:
        now = datetime.now(UTC)

        session_data: dict[str, Any] = {
            "user_id": user_id,
            "jti": jti,
            "created_at": now.isoformat(),
            "expires_at": (now + timedelta(seconds=expires_in)).isoformat(),
        }

        result = await self.redis.eval(
            CREATE_SESSION_SCRIPT,
            2,
            f"user_sessions:{user_id}",
            f"session:{jti}",
            jti,
            json.dumps(session_data),
            expires_in,
            self.MAX_SESSIONS,
        )

        if result == 0:
            raise SessionLimitExceededError(
                "Maximum number of simultaneous sessions reached"
            )

    async def is_session_active(self, user_id: int, jti: str) -> bool:
        session_data = await self.redis.get(f"session:{jti}")

        if session_data is None:
            return False

        try:
            session = json.loads(session_data)
        except (json.JSONDecodeError, TypeError):
            return False

        return session.get("user_id") == user_id and session.get("jti") == jti

    async def revoke_session(self, user_id: int, jti: str) -> bool:
        result = await self.redis.eval(
            REVOKE_SESSION_SCRIPT,
            2,
            f"user_sessions:{user_id}",
            f"session:{jti}",
            jti,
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
    ) -> list[dict[str, Any]]:
        result = await self.redis.eval(
            LIST_SESSIONS_SCRIPT,
            1,
            f"user_sessions:{user_id}",
            user_id,
        )

        sessions: list[Any] = []

        for session_data in result:
            try:
                session = json.loads(session_data)
            except (json.JSONDecodeError, TypeError):
                continue

            sessions.append(session)

        return sessions

