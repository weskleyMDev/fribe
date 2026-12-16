from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from redis.asyncio import Redis
from redis.exceptions import RedisError

from fribe_api.v1.core.constants import (
    LOGIN_RATE_LIMIT,
    RATE_LIMIT_WINDOW_SECONDS,
    TOKEN_URL,
)
from fribe_api.v1.core.exceptions.user import UserByIdNotFoundError
from fribe_api.v1.core.secutiry import decode_access_token
from fribe_api.v1.database.dependencies import UnitOfWorkDep
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.models.user import User
from fribe_api.v1.schemas.access_token_payload import AccessTokenPayload
from fribe_api.v1.services.rate_limit import RateLimitService
from fribe_api.v1.services.session import SessionService
from fribe_api.v1.services.user import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=TOKEN_URL)

AccessTokenDep = Annotated[str, Depends(oauth2_scheme)]


async def get_access_token_payload(
    token: AccessTokenDep,
) -> AccessTokenPayload:
    payload = decode_access_token(token)
    return AccessTokenPayload.model_validate(payload)


AccessTokenPayloadDep = Annotated[
    AccessTokenPayload,
    Depends(get_access_token_payload),
]


async def get_current_user(
    request: Request, payload: AccessTokenPayloadDep, uow: UnitOfWorkDep
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        redis_client: Redis = request.app.state.redis
        session_service = SessionService(redis_client)

        is_active = await session_service.is_session_active(
            payload.sub, str(payload.jti)
        )

        if not is_active:
            raise credentials_exception

        user_service = UserService(uow.session)

        return await user_service.get_by_id(payload.sub)

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
        UserByIdNotFoundError,
    ) as err:
        raise credentials_exception from err


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def _enforce_rate_limit(
    request: Request,
    response: Response,
    scope: str,
    identifier_type: str,
    identifier: str,
    limit: int,
    window_seconds: int,
) -> None:
    redis_client = request.app.state.redis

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

    prefix = (
        "X-RateLimit-User" if identifier_type == "user" else "X-RateLimit-Ip"
    )

    headers = {
        f"{prefix}-Limit": str(result.limit),
        f"{prefix}-Remaining": str(result.remaining),
        f"{prefix}-Reset": str(result.retry_after),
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


async def login_rate_limit(
    request: Request,
    response: Response,
) -> None:
    client_ip = request.client.host if request.client else "unknown"

    await _enforce_rate_limit(
        request=request,
        response=response,
        scope="login",
        identifier_type="ip",
        identifier=client_ip,
        limit=LOGIN_RATE_LIMIT,
        window_seconds=RATE_LIMIT_WINDOW_SECONDS,
    )


def require_role(required_role: RoleType) -> Callable[..., User]:
    def role_checker(current_user: CurrentUserDep) -> User:
        if current_user.role.name != required_role.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_checker


AdminUserDep = Annotated[User, Depends(require_role(RoleType.ADMIN))]
RegularUserDep = Annotated[User, Depends(require_role(RoleType.USER))]
