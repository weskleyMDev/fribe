from fastapi import APIRouter, Path, Query, status

from fribe_api.v1.api.dependencies import ProductServiceDep
from fribe_api.v1.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)

router = APIRouter()


@router.post(
    "/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED
)
async def create_product(
    service: ProductServiceDep, data: ProductCreate
) -> ProductResponse:
    return await service.create(data)


@router.get("/", response_model=list[ProductResponse])
async def get_all(
    service: ProductServiceDep, skip: int = Query(0, ge=0)
) -> list[ProductResponse]:
    return await service.get_all(skip)


@router.get("/id/{product_id}", response_model=ProductResponse)
async def get_by_id(
    service: ProductServiceDep, product_id: int = Path(..., gt=0)
) -> ProductResponse:
    return await service.get_by_id(product_id)


@router.get("/sku/{product_sku}", response_model=ProductResponse)
async def get_by_sku(
    service: ProductServiceDep, product_sku: str
) -> ProductResponse:
    return await service.get_by_sku(product_sku)


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(
    service: ProductServiceDep,
    data: ProductUpdate,
    product_id: int = Path(..., gt=0),
) -> ProductResponse:
    return await service.update(product_id, data)
