from fastapi import APIRouter, Depends, Path

from fribe_api.api.dependencies import SaleServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.models.role import RoleType
from fribe_api.schemas.sale import SaleResponse

router = APIRouter(
    prefix="/admin/sales",
    tags=["Admin - Sales"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.post("/{sale_id}", response_model=SaleResponse)
async def cancel_sale(service: SaleServiceDep, sale_id: int = Path(..., gt=0)):
    return await service.cancel(sale_id)


@router.get("/{sale_id}", response_model=SaleResponse)
async def get_sale_by_id(
    service: SaleServiceDep, sale_id: int = Path(..., gt=0)
):
    return await service.get_by_id(sale_id)
