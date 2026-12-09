from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from fribe_api.api.dependencies import AuthenticateUserDep
from fribe_api.schemas.token import TokenResponse
from fribe_api.services.auth import InvalidCredentialsError

router = APIRouter(prefix="/auth", tags=["Authentication"])

LoginFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]


@router.post("/login", response_model=TokenResponse)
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
