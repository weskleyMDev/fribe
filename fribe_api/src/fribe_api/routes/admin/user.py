from fastapi import APIRouter, Depends, Path, status

from fribe_api.api.dependencies import UserServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.models.role import RoleType
from fribe_api.schemas.user import UserCreate, UserResponse

router = APIRouter(
    prefix="/admin/users",
    tags=["Admin - Users"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.post(
    "/", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def create_user(data: UserCreate, user_service: UserServiceDep):
    return await user_service.create(data)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_service: UserServiceDep, user_id: int = Path(..., gt=0)
):
    return await user_service.get_by_id(user_id)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_service: UserServiceDep, user_id: int = Path(..., gt=0)
):
    await user_service.delete(user_id)
