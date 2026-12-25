from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from fribe_api.v1.api.dependencies import SaleCommandServiceDep
from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse

# from fribe_api.v1.schemas.sale_payment import SalePaymentCreate

router = APIRouter()


@router.post("/", response_model=SaleResponse)
async def create_sale(service: SaleCommandServiceDep, data: SaleCreate):
    sale, created = await service.create(data)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        content=sale.model_dump(mode="json"),
    )


# @router.post(
#     "/{sale_id}/payments",
#     response_model=SaleResponse,
#     status_code=status.HTTP_201_CREATED,
# )
# async def add_payment(
#     sale_id: int,
#     data: SalePaymentCreate,
#     service: SaleCommandServiceDep,
# ):
#     return await service.add_payment(sale_id, data)


# @router.get("/", response_model=list[SaleResponse])
# async def get_all_sales(service: SaleCommandServiceDep, skip: int = Query(0, ge=0)):
#     return await service.get_all(skip)
