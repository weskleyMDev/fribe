from fastapi import APIRouter

# from fribe_api.v1.api.dependencies import SaleCommandServiceDep
# from fribe_api.v1.schemas.sale import SaleResponse

router = APIRouter()


# @router.post("/{sale_id}", response_model=SaleResponse)
# async def cancel_sale(service: SaleCommandServiceDep, sale_id: int = Path(..., gt=0)):
#     return await service.cancel(sale_id)


# @router.get("/{sale_id}", response_model=SaleResponse)
# async def get_sale_by_id(
#     service: SaleCommandServiceDep, sale_id: int = Path(..., gt=0)
# ):
#     return await service.get_by_id(sale_id)
