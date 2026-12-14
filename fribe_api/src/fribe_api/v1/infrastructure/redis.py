import redis.asyncio as redis
from redis.asyncio import Redis

from fribe_api.v1.database.settings import settings


class RedisConnection:
    def __init__(self) -> None:
        self.client: Redis | None = None

    async def connect(self):
        self.client = redis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )

        await self.client.ping()  # type: ignore

    async def disconnect(self):
        if self.client:
            await self.client.aclose()
            self.client = None


redis_connection = RedisConnection()
