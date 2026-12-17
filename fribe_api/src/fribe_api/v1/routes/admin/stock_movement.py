from fastapi import APIRouter, status

from fribe_api.v1.api.dependencies import StockMovementServiceDep
from fribe_api.v1.schemas.stock_movement import (
    StockMovementCreate,
    StockMovementResponse,
)

router = APIRouter()


@router.post(
    "/",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_stock_movement(
    service: StockMovementServiceDep, data: StockMovementCreate
):
    return await service.create(data)


@router.get("/", response_model=list[StockMovementResponse])
async def get_all_movements(service: StockMovementServiceDep):
    return await service.get_all()
