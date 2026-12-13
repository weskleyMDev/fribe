from fastapi import APIRouter, Depends, Path, Query, status

from fribe_api.api.dependencies import CategoryServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.enums.role import RoleType
from fribe_api.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
)

router = APIRouter(
    prefix="/admin/categories",
    tags=["Admin - Categories"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.post(
    "/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED
)
async def create_category(
    service: CategoryServiceDep, data: CategoryCreate
) -> CategoryResponse:
    return await service.create(data)


@router.get("/", response_model=list[CategoryResponse])
async def get_all(
    service: CategoryServiceDep, skip: int = Query(0, ge=0)
) -> list[CategoryResponse]:
    return await service.get_all(skip)


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    service: CategoryServiceDep, category_id: int = Path(..., gt=0)
) -> CategoryResponse:
    return await service.get_by_id(category_id)


@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(
    service: CategoryServiceDep,
    data: CategoryUpdate,
    category_id: int = Path(..., gt=0),
) -> CategoryResponse:
    return await service.update(category_id, data)
