from typing import Protocol

import redis.asyncio as redis
from redis.asyncio import Redis

from fribe_api.v1.database.settings import settings


class _RedisPing(Protocol):
    async def ping(self) -> bool: ...


class RedisConnection:
    def __init__(self) -> None:
        self.client: Redis | None = None

    async def connect(self) -> Redis:
        client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
            socket_connect_timeout=5,
            socket_timeout=5,
        )

        try:
            await client.ping()
        except BaseException:
            await client.aclose()
            raise

        self.client = client
        return client

    async def disconnect(self) -> None:
        if self.client is not None:
            client = self.client
            self.client = None
            await client.aclose()
