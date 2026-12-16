from collections.abc import Awaitable, Callable

from fastapi import HTTPException, Request, Response, status
from redis.asyncio import Redis
from redis.exceptions import RedisError

from fribe_api.v1.services.rate_limit import RateLimitService

from .dependencies import CurrentUserDep


async def _enforce_rate_limit(
    request: Request,
    response: Response,
    scope: str,
    identifier_type: str,
    identifier: str,
    limit: int,
    window_seconds: int,
) -> None:
    redis_client: Redis | None = getattr(
        request.app.state,
        "redis",
        None,
    )

    if redis_client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Rate limiting service temporarily unavailable",
            headers={"Retry-After": "5"},
        )

    key = f"rate_limit:{scope}:{identifier_type}:{identifier}"

    service = RateLimitService(redis_client)

    try:
        result = await service.check(
            key=key,
            limit=limit,
            window_seconds=window_seconds,
        )
    except RedisError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Rate limiting service temporarily unavailable",
            headers={"Retry-After": "5"},
        ) from exc

    headers = {
        "X-RateLimit-Limit": str(result.limit),
        "X-RateLimit-Remaining": str(result.remaining),
        "X-RateLimit-Reset": str(result.retry_after),
    }

    if result.exceeded:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Try again later.",
            headers={
                **headers,
                "Retry-After": str(result.retry_after),
            },
        )

    response.headers.update(headers)


def rate_limit_by_ip(
    scope: str,
    limit: int,
    window_seconds: int = 60,
) -> Callable[..., Awaitable[None]]:

    async def dependency(
        request: Request,
        response: Response,
    ) -> None:
        client_ip = request.client.host if request.client else "unknown"

        await _enforce_rate_limit(
            request=request,
            response=response,
            scope=scope,
            identifier_type="ip",
            identifier=client_ip,
            limit=limit,
            window_seconds=window_seconds,
        )

    return dependency


def rate_limit_by_user(
    scope: str,
    limit: int,
    window_seconds: int = 60,
) -> Callable[..., Awaitable[None]]:

    async def dependency(
        request: Request,
        response: Response,
        current_user: CurrentUserDep,
    ) -> None:

        await _enforce_rate_limit(
            request=request,
            response=response,
            scope=scope,
            identifier_type="user",
            identifier=str(current_user.id),
            limit=limit,
            window_seconds=window_seconds,
        )

    return dependency
