import pytest
from redis.asyncio import Redis

from fribe_api.v1.core.constants import MAX_SESSION, MIN_LENGTH
from fribe_api.v1.services.rate_limit import RateLimitService


@pytest.mark.asyncio
async def test_allows_requests_within_limit(test_redis: Redis):
    service = RateLimitService(test_redis)

    result = await service.check(
        key="test:rate_limit:user:1",
        limit=3,
        window_seconds=60,
    )

    assert result.limit == MAX_SESSION
    assert result.remaining == MIN_LENGTH
    assert result.exceeded is False
    assert result.retry_after > 0


@pytest.mark.asyncio
async def test_blocks_requests_exceeding_limit(test_redis: Redis):
    service = RateLimitService(test_redis)

    key = "test:rate_limit:user:2"

    for _ in range(3):
        await service.check(key, limit=3, window_seconds=60)

    result = await service.check(key, limit=3, window_seconds=60)

    assert result.remaining == 0
    assert result.exceeded is True
    assert result.retry_after > 0
