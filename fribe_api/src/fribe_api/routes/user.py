from fastapi import APIRouter

from fribe_api.api.dependencies import UserServiceDep
from fribe_api.core.dependencies import CurrentUserDep
from fribe_api.schemas.user import UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=list[UserResponse])
async def get_all_users(user: UserServiceDep, current_user: CurrentUserDep):
    return await user.get_all()
