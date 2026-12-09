from fastapi import APIRouter, status

from fribe_api.api.dependencies import UserServiceDep
from fribe_api.core.dependencies import CurrentUserDep
from fribe_api.schemas.user import UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=list[UserResponse])
async def get_all_users(user: UserServiceDep, current_user: CurrentUserDep):
    return await user.get_all()


@router.get("/me", response_model=UserResponse)
async def get_me(user_service: UserServiceDep, current_user: CurrentUserDep):
    return await user_service.get_by_email(current_user.email)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    data: UserUpdate,
    user_service: UserServiceDep,
    current_user: CurrentUserDep,
):
    return await user_service.update(current_user.id, data)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(
    user_service: UserServiceDep, current_user: CurrentUserDep
):
    await user_service.delete(current_user.id)
