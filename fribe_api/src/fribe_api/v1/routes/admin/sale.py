from fastapi import APIRouter, Path, status

from fribe_api.v1.api.dependencies import SaleCommandServiceDep
from fribe_api.v1.schemas.sale import SaleResponse

router = APIRouter()


@router.post("/{sale_id}", response_model=SaleResponse)
async def cancel_sale(
    service: SaleCommandServiceDep, sale_id: int = Path(..., gt=0)
):
    return await service.cancel(sale_id)


@router.patch(
    "/sale-payments/{payment_id}/confirm",
    response_model=SaleResponse,
    status_code=status.HTTP_200_OK,
)
async def confirm_payment(
    payment_id: int,
    service: SaleCommandServiceDep,
):
    return await service.confirm_payment(payment_id)
