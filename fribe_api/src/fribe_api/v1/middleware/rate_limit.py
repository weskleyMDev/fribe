from collections.abc import Awaitable, Callable
import time

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse

from fribe_api.v1.core.constants import (
    INCREMENT_SCRIPT,
    RATE_LIMIT,
    WINDOW_SECONDS,
)


async def rate_limit_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
):

    redis_client = request.app.state.redis

    client_ip = request.client.host if request.client else "unknown"

    current_time = int(time.time())
    window_id = current_time // WINDOW_SECONDS

    redis_key = f"rate_limit:{client_ip}:{window_id}"

    request_count = await redis_client.eval(
        INCREMENT_SCRIPT, 1, redis_key, WINDOW_SECONDS
    )

    remaining = max(0, RATE_LIMIT - request_count)

    if request_count > RATE_LIMIT:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Too mane requests. Try again later"},
            headers={
                "Retry-After": str(
                    WINDOW_SECONDS - current_time % WINDOW_SECONDS
                ),
                "X-RateLimit-Limit": str(RATE_LIMIT),
                "X-RateLimit-Remaining": "0",
            },
        )

    response = await call_next(request)

    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT)
    response.headers["X-RateLimit-Remaining"] = str(remaining)

    return response
