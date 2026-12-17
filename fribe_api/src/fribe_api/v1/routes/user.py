from fastapi import APIRouter, Query, status

from fribe_api.v1.api.dependencies import UserServiceDep
from fribe_api.v1.core.dependencies import CurrentUserDep
from fribe_api.v1.schemas.user import UserResponse, UserUpdate

router = APIRouter()


@router.get(
    "/", response_model=list[UserResponse], description="Show all users"
)
async def get_all_users(user: UserServiceDep, skip: int = Query(0, ge=0)):
    return await user.get_all(skip)


@router.get("/me", response_model=UserResponse, description="Show me")
async def get_me(user_service: UserServiceDep, current_user: CurrentUserDep):
    return await user_service.get_by_email(current_user.email)


@router.patch("/me", response_model=UserResponse, description="Update me")
async def update_me(
    data: UserUpdate,
    user_service: UserServiceDep,
    current_user: CurrentUserDep,
):
    return await user_service.update(current_user.id, data)


@router.delete(
    "/me", status_code=status.HTTP_204_NO_CONTENT, description="Delete me"
)
async def delete_me(
    user_service: UserServiceDep, current_user: CurrentUserDep
):
    await user_service.delete(current_user.id)
