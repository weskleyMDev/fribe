from typing import Annotated

from fastapi import APIRouter, Path, Query, status
from fastapi.responses import JSONResponse

from fribe_api.v1.api.dependencies import (
    SaleCommandServiceDep,
    SaleQueryServiceDep,
)
from fribe_api.v1.schemas.sale import (
    SaleCreate,
    SaleCursor,
    SalePage,
    SalePageFilters,
    SalePageQuery,
    SalePaymentCreate,
    SaleResponse,
)

router = APIRouter()


@router.post("/", response_model=SaleResponse)
async def create_sale(service: SaleCommandServiceDep, data: SaleCreate):
    sale, created = await service.create(data)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        content=sale.model_dump(mode="json"),
    )


@router.get("/", response_model=SalePage)
async def get_sales(
    service: SaleQueryServiceDep, params: Annotated[SalePageQuery, Query()]
) -> SalePage:

    return await service.get_sale_page(
        cursor=SaleCursor.decode(params.cursor) if params.cursor else None,
        limit=params.limit,
        filters=SalePageFilters.model_validate(params),
    )


@router.get("/{sale_id}", response_model=SaleResponse)
async def get_sale(
    service: SaleQueryServiceDep, sale_id: int = Path(..., gt=0)
) -> SaleResponse:
    return await service.get_by_id(sale_id)


@router.post(
    "/{sale_id}/payments",
    response_model=SaleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_payment(
    sale_id: int,
    data: SalePaymentCreate,
    service: SaleCommandServiceDep,
):
    return await service.add_payment(sale_id, data)
