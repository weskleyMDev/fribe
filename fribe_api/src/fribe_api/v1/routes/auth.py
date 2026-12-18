from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from fribe_api.v1.api.dependencies import (
    AuthenticateUserDep,
    SessionServiceDep,
)
from fribe_api.v1.core.cookies import delete_session_cookie, set_session_cookie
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
from fribe_api.v1.schemas.session import SessionResponse
from fribe_api.v1.schemas.token import LoginResponse
from fribe_api.v1.services.auth import InvalidCredentialsError
from fribe_api.v1.services.session import SessionLimitExceededError

router = APIRouter()

LoginFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post(
    "/login",
    response_model=LoginResponse,
    dependencies=[Depends(login_rate_limit)],
    include_in_schema=False,
)
async def login(
    response: Response, auth: AuthenticateUserDep, form_data: LoginFormDep
) -> LoginResponse:
    try:
        session = await auth.authenticate_user(
            form_data.username, form_data.password
        )

        set_session_cookie(response, session.session_id)

        return LoginResponse(csrf_token=session.csrf_token)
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
    session: CurrentUserSessionDep,
    session_service: SessionServiceDep,
):
    await session_service.revoke_session(
        user_id=current_user.id,
        session_ref=session.session_ref,
    )

    delete_session_cookie(response)


@router.get(
    "/sessions",
    response_model=list[SessionResponse],
    dependencies=[Depends(list_sessions_rate_limit)],
)
async def list_sessions(
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
) -> list[SessionResponse]:

    return await session_service.list_active_sessions(user_id=current_user.id)


@router.delete(
    "/sessions/{session_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(revoke_session_rate_limit)],
)
async def revoke_session(
    session_ref: UUID,
    current_user: CurrentUserDep,
    session_service: SessionServiceDep,
):
    revoked = await session_service.revoke_session(
        user_id=current_user.id,
        session_ref=str(session_ref),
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

    delete_session_cookie(response)
