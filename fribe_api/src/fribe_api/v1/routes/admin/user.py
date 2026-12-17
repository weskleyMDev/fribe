from fastapi import APIRouter, Path, status

from fribe_api.v1.api.dependencies import UserServiceDep
from fribe_api.v1.core.dependencies import CurrentUserDep
from fribe_api.v1.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter()


@router.post(
    "/", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def create_user(data: UserCreate, user_service: UserServiceDep):
    return await user_service.create(data)


@router.get("/me", response_model=UserResponse, description="Show me")
async def get_me(user_service: UserServiceDep, current_user: CurrentUserDep):
    return await user_service.get_by_email(current_user.email)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_service: UserServiceDep, user_id: int = Path(..., gt=0)
):
    return await user_service.get_by_id(user_id)


@router.patch("/{user_id}")
async def update_user(
    service: UserServiceDep, data: UserUpdate, user_id: int = Path(..., gt=0)
) -> UserResponse:
    return await service.update(user_id, data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_service: UserServiceDep, user_id: int = Path(..., gt=0)
):
    await user_service.delete(user_id)
