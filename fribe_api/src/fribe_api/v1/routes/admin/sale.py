from fastapi import APIRouter, Path

from fribe_api.v1.api.dependencies import SaleCommandServiceDep
from fribe_api.v1.schemas.sale import SaleResponse

router = APIRouter()


@router.post("/{sale_id}", response_model=SaleResponse)
async def cancel_sale(
    service: SaleCommandServiceDep, sale_id: int = Path(..., gt=0)
):
    return await service.cancel(sale_id)
