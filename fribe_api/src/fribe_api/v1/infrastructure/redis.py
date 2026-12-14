import redis.asyncio as redis
from redis.asyncio import Redis


class RedisConnection:
    def __init__(self) -> None:
        self.client: Redis | None = None

    async def connect(self):
        self.client = redis.from_url(
            "redis://localhost:6379", encoding="utf-8", decode_response=True
        )

        await self.client.ping()  # type: ignore

    async def disconnect(self):
        if self.client is not None:
            await self.client.aclose()
            self.client = None


redis_connection = RedisConnection()
