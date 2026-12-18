from fastapi import APIRouter, Path, Query

from fribe_api.v1.api.dependencies import ProductServiceDep
from fribe_api.v1.schemas.product import ProductResponse

router = APIRouter()


@router.get("/", response_model=list[ProductResponse])
async def get_products(
    service: ProductServiceDep, skip: int = Query(0, ge=0)
) -> list[ProductResponse]:
    return await service.get_all(skip)


@router.get("/id/{product_id}", response_model=ProductResponse)
async def get_by_id(
    service: ProductServiceDep, product_id: int = Path(..., gt=0)
) -> ProductResponse:
    return await service.get_by_id(product_id)
