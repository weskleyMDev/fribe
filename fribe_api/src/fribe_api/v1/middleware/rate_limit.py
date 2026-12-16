from collections.abc import Awaitable, Callable

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError

from fribe_api.v1.core.constants import RATE_LIMIT, WINDOW_SECONDS
from fribe_api.v1.services.rate_limit import RateLimitService


async def rate_limit_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    if getattr(request.app.state, "disable_rate_limit", False):
        return await call_next(request)

    redis_client: Redis | None = getattr(
        request.app.state,
        "redis",
        None,
    )

    if redis_client is None:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "detail": "Rate limiting service temporarily unavailable"
            },
            headers={"Retry-After": "5"},
        )

    client_ip = request.client.host if request.client else "unknown"

    redis_key = f"rate_limit:global:ip:{client_ip}"

    try:
        rate_limit_service = RateLimitService(redis_client)

        result = await rate_limit_service.check(
            key=redis_key, limit=RATE_LIMIT, window_seconds=WINDOW_SECONDS
        )
    except RedisError:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "detail": "Rate limiting service temporarily unavailable"
            },
            headers={"Retry-After": "5"},
        )

    headers = {
        "X-RateLimit-Global-Limit": str(result.limit),
        "X-RateLimit-Global-Remaining": str(result.remaining),
        "X-RateLimit-Global-Reset": str(result.retry_after),
    }

    if result.exceeded:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Too many requests. Try again later."},
            headers={
                **headers,
                "Retry-After": str(result.retry_after),
            },
        )

    response = await call_next(request)

    response.headers.update(headers)

    return response
