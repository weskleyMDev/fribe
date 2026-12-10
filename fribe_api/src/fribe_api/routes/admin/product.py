from fastapi import APIRouter, Depends, status

from fribe_api.api.dependencies import ProductServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.models.role import RoleType
from fribe_api.schemas.product import ProductCreate, ProductResponse

router = APIRouter(
    prefix="/admin/products",
    tags=["Admin - Products"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.post(
    "/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED
)
async def create_product(service: ProductServiceDep, data: ProductCreate):
    return await service.create(data)
