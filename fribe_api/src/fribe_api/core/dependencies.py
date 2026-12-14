from collections.abc import Callable
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt

from fribe_api.core.exceptions.user import UserByIdNotFoundError
from fribe_api.core.secutiry import decode_access_token
from fribe_api.database.dependencies import UnitOfWorkDep
from fribe_api.enums.role import RoleType
from fribe_api.models.user import User
from fribe_api.services.user import UserService

MAX_INT = 2_147_483_647

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

AccessTokenDep = Annotated[str, Depends(oauth2_scheme)]


async def get_current_user(token: AccessTokenDep, uow: UnitOfWorkDep):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)

        subject = payload.get("sub")
        jti = payload.get("jti")

        if not isinstance(subject, str):
            raise ValueError("Invalid token subject")

        if not isinstance(jti, str):
            raise ValueError("Invalid token ID")

        UUID(jti)

        user_id = int(subject)

        if not 1 <= user_id <= MAX_INT:
            raise ValueError("Invalid user ID")

        user_service = UserService(uow.session)

        return await user_service.get_by_id(user_id)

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
