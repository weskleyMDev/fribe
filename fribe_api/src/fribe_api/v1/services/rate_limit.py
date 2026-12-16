from redis.asyncio import Redis

from fribe_api.v1.core.redis_scripts import INCREMENT_SCRIPT
from fribe_api.v1.schemas.rate_limit import RateLimitResult


class RateLimitService:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def check(
        self, key: str, limit: int, window_seconds: int
    ) -> RateLimitResult:
        result = await self.redis.eval(
            INCREMENT_SCRIPT, 1, key, window_seconds
        )

        count, ttl = result

        return RateLimitResult(
            limit=limit,
            remaining=max(0, limit - count),
            retry_after=max(0, ttl),
            exceeded=count > limit,
        )
