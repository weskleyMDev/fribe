from fastapi import APIRouter, Path

from fribe_api.v1.api.dependencies import SaleServiceDep
from fribe_api.v1.schemas.sale import SaleResponse

router = APIRouter()


@router.post("/{sale_id}", response_model=SaleResponse)
async def cancel_sale(service: SaleServiceDep, sale_id: int = Path(..., gt=0)):
    return await service.cancel(sale_id)


@router.get("/{sale_id}", response_model=SaleResponse)
async def get_sale_by_id(
    service: SaleServiceDep, sale_id: int = Path(..., gt=0)
):
    return await service.get_by_id(sale_id)
