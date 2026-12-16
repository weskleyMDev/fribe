from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from fribe_api.v1.api.dependencies import (
    AuthenticateUserDep,
    SessionServiceDep,
)
from fribe_api.v1.core.dependencies import (
    AccessTokenPayloadDep,
    CurrentUserDep,
)
from fribe_api.v1.core.rate_limits import revoke_all_sessions_rate_limit
from fribe_api.v1.core.rate_limits.auth import (
    list_sessions_rate_limit,
    login_rate_limit,
    logout_rate_limit,
    revoke_session_rate_limit,
)
from fribe_api.v1.schemas.session import SessionResponse
from fribe_api.v1.schemas.token import TokenResponse
from fribe_api.v1.services.auth import InvalidCredentialsError
from fribe_api.v1.services.session import SessionLimitExceededError

router = APIRouter()

LoginFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post(
    "/login",
    response_model=TokenResponse,
    include_in_schema=False,
    dependencies=[Depends(login_rate_limit)],
)
async def login(auth: AuthenticateUserDep, form_data: LoginFormDep):
    try:
        access_token = await auth.authenticate_user(
            form_data.username, form_data.password
        )

        return TokenResponse(access_token=access_token)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except SessionLimitExceededError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Maximum number of simultaneous sessions reached. "
            "Please revoke an existing session before logging in.",
        ) from exc


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(logout_rate_limit)],
)
async def logout(
    current_user: CurrentUserDep,
    payload: AccessTokenPayloadDep,
    session_service: SessionServiceDep,
):
    await session_service.revoke_session(
        user_id=current_user.id,
        jti=str(payload.jti),
    )


@router.get(
    "/sessions",
    response_model=list[SessionResponse],
    dependencies=[Depends(list_sessions_rate_limit)],
)
async def list_sessions(
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
):
    sessions = await session_service.list_active_sessions(
        user_id=current_user.id,
    )

    return [
        {
            "jti": session["jti"],
            "created_at": session["created_at"],
            "expires_at": session["expires_at"],
        }
        for session in sessions
    ]


@router.delete(
    "/sessions/{jti}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(revoke_session_rate_limit)],
)
async def revoke_session(
    jti: UUID,
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
):
    revoked = await session_service.revoke_session(
        user_id=current_user.id,
        jti=str(jti),
    )

    if not revoked:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )


@router.delete(
    "/sessions",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(revoke_all_sessions_rate_limit)],
)
async def revoke_all_sessions(
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
):
    await session_service.revoke_all_sessions(
        user_id=current_user.id,
    )
