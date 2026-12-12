from fastapi import APIRouter, Depends, status

from fribe_api.api.dependencies import StockMovementServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.models.role import RoleType
from fribe_api.schemas.stock_movement import (
    StockMovementCreate,
    StockMovementResponse,
)

router = APIRouter(
    prefix="/admin/stock-movements",
    tags=["Admin - Stock Movements"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.post(
    "/",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_stock_movement(
    service: StockMovementServiceDep, data: StockMovementCreate
):
    return await service.create(data)
