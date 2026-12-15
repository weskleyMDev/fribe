import pytest
from redis.asyncio import Redis


@pytest.mark.asyncio
async def test_redis_connection(test_redis: Redis):
    result = await test_redis.ping()

    assert result is True
