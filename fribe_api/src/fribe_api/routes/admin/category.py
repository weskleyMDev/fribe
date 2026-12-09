from fastapi import APIRouter, Depends, status

from fribe_api.api.dependencies import CategoryServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.models.role import RoleType
from fribe_api.schemas.category import CategoryCreate, CategoryResponse

router = APIRouter(
    prefix="/admin/categories",
    tags=["Admin - Categories"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.post(
    "/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED
)
async def create_category(service: CategoryServiceDep, data: CategoryCreate):
    return await service.create(data)


@router.get("/", response_model=list[CategoryResponse])
async def get_all(service: CategoryServiceDep):
    return await service.get_all()
