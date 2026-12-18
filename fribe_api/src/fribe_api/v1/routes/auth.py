from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from fribe_api.v1.api.dependencies import (
    AuthenticateUserDep,
    SessionServiceDep,
)
from fribe_api.v1.core.dependencies import (
    CurrentUserDep,
    CurrentUserSessionDep,
)
from fribe_api.v1.core.rate_limits.auth import (
    list_sessions_rate_limit,
    login_rate_limit,
    logout_rate_limit,
    revoke_all_sessions_rate_limit,
    revoke_session_rate_limit,
)
from fribe_api.v1.database.settings import settings
from fribe_api.v1.schemas.session import SessionResponse
from fribe_api.v1.services.auth import InvalidCredentialsError
from fribe_api.v1.services.session import SessionLimitExceededError

router = APIRouter()

LoginFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post(
    "/login",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(login_rate_limit)],
    include_in_schema=False,
)
async def login(
    response: Response, auth: AuthenticateUserDep, form_data: LoginFormDep
):
    try:
        session = await auth.authenticate_user(
            form_data.username, form_data.password
        )

        response.set_cookie(
            key=settings.SESSION_COOKIE_NAME,
            value=session.session_id,
            httponly=True,
            secure=False,
            samesite="lax",
            path="/",
            max_age=settings.SESSION_EXPIRE_MINUTES * 60,
        )
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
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
    response: Response,
    current_user: CurrentUserDep,
    session_id: CurrentUserSessionDep,
    session_service: SessionServiceDep,
):
    await session_service.revoke_session(
        user_id=current_user.id,
        session_id=session_id,
    )

    response.delete_cookie(
        key=settings.SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=False,
        samesite="lax",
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

    return [SessionResponse.model_validate(session) for session in sessions]


@router.delete(
    "/sessions/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(revoke_session_rate_limit)],
)
async def revoke_session(
    session_id: str,
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
):
    revoked = await session_service.revoke_session(
        user_id=current_user.id,
        session_id=session_id,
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
    response: Response,
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
):
    await session_service.revoke_all_sessions(
        user_id=current_user.id,
    )

    response.delete_cookie(
        key=settings.SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=False,
        samesite="lax",
    )
