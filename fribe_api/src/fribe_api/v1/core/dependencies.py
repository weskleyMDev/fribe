from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer

from fribe_api.v1.api.shared_dependencies import (
    SessionServiceDep,
    UserServiceDep,
)
from fribe_api.v1.core.constants import (
    TOKEN_URL,
)
from fribe_api.v1.core.exceptions.auth import (
    AuthenticationError,
    InvalidSessionIdError,
)
from fribe_api.v1.core.exceptions.user import UserByIdNotFoundError
from fribe_api.v1.core.secutiry import decode_access_token
from fribe_api.v1.core.shared_dependencies import CurrentSessionDep
from fribe_api.v1.database.settings import settings
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.models.user import User
from fribe_api.v1.schemas.access_token_payload import AccessTokenPayload
from fribe_api.v1.schemas.session import StoredSessionData
from fribe_api.v1.schemas.user import UserResponse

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
    request: Request,
    session: CurrentSessionDep,
    user_service: UserServiceDep,
    session_service: SessionServiceDep,
) -> UserResponse:
    csrf_token_exception = HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Invalid CSRF Token",
    )
    origin_exception = HTTPException(
        status_code=status.HTTP_403_FORBIDDEN, detail="Invalid request origin"
    )

    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        csrf_token = request.headers.get("X-CSRF-Token")

        if not csrf_token:
            raise csrf_token_exception

        session_id = request.cookies.get(
            settings.SESSION_COOKIE_ID.get_secret_value()
        )

        if session_id is None:
            raise InvalidSessionIdError

        is_valid_csrf = await session_service.verify_csrf_token(
            session_id, csrf_token
        )

        if not is_valid_csrf:
            raise csrf_token_exception

        origin = request.headers.get("Origin")

        if origin != settings.FRONTEND_ORIGIN:
            raise origin_exception

    try:
        return await user_service.get_by_id(session.user_id)

    except UserByIdNotFoundError as err:
        raise AuthenticationError from err


CurrentUserDep = Annotated[UserResponse, Depends(get_current_user)]


async def get_current_session(
    session: CurrentSessionDep,
    current_user: CurrentUserDep,
) -> StoredSessionData:
    if session.user_id != current_user.id:
        raise AuthenticationError

    return session


CurrentUserSessionDep = Annotated[
    StoredSessionData, Depends(get_current_session)
]


def require_role(required_role: RoleType) -> Callable[..., UserResponse]:
    def role_checker(current_user: CurrentUserDep) -> UserResponse:
        if current_user.role.name != required_role.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_checker


AdminUserDep = Annotated[User, Depends(require_role(RoleType.ADMIN))]
RegularUserDep = Annotated[User, Depends(require_role(RoleType.USER))]
