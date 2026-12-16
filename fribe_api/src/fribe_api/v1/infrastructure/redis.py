from typing import Protocol, cast

import redis.asyncio as redis
from redis.asyncio import Redis

from fribe_api.v1.database.settings import settings


class _RedisPing(Protocol):
    async def ping(self) -> bool: ...


class RedisConnection:
    def __init__(self) -> None:
        self.client: Redis | None = None

    async def connect(self) -> None:
        client = redis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )

        try:
            await cast(_RedisPing, client).ping()
        except Exception:
            await client.aclose()
            raise

        self.client = client

    async def disconnect(self) -> None:
        if self.client is not None:
            await self.client.aclose()
            self.client = None


redis_connection = RedisConnection()
