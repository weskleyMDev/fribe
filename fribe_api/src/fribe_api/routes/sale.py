from fastapi import APIRouter, Depends, status

from fribe_api.api.dependencies import SaleServiceDep
from fribe_api.core.dependencies import get_current_user
from fribe_api.schemas.sale import SaleCreate, SaleResponse
from fribe_api.schemas.sale_payment import SalePaymentCreate

router = APIRouter(
    prefix="/sales", tags=["Sales"], dependencies=[Depends(get_current_user)]
)


@router.post(
    "/", response_model=SaleResponse, status_code=status.HTTP_201_CREATED
)
async def create_sale(service: SaleServiceDep, data: SaleCreate):
    return await service.create(data)


@router.post(
    "/{sale_id}/payments",
    response_model=SaleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_payment(
    sale_id: int,
    data: SalePaymentCreate,
    service: SaleServiceDep,
):
    return await service.add_payment(sale_id, data)


@router.get("/", response_model=list[SaleResponse])
async def get_all_sales(service: SaleServiceDep):
    return await service.get_all()
