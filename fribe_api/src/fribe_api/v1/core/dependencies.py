from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from redis.asyncio import Redis

from fribe_api.v1.core.constants import (
    TOKEN_URL,
)
from fribe_api.v1.core.exceptions.user import UserByIdNotFoundError
from fribe_api.v1.core.secutiry import decode_access_token
from fribe_api.v1.database.dependencies import UnitOfWorkDep
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.models.user import User
from fribe_api.v1.schemas.access_token_payload import AccessTokenPayload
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
