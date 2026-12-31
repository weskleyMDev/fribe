from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.stock_movement import (
    InsufficientStockError,
    StockMovementNotFoundError,
    StockMovementProductNotFoundError,
)
from fribe_api.v1.enums.stock_movement import MovementType
from fribe_api.v1.models.stock_movement import StockMovement
from fribe_api.v1.repositories.stock_movement import StockMovementRepository
from fribe_api.v1.schemas.product import validate_unit_quantity
from fribe_api.v1.schemas.stock_movement import (
    StockMovementCreate,
    StockMovementResponse,
)


class StockMovementService:
    def __init__(self, session: AsyncSession, user_id: int) -> None:
        self.repository = StockMovementRepository(session)
        self.user_id = user_id

    @staticmethod
    def _to_response(
        movement: StockMovement,
    ) -> StockMovementResponse:
        return StockMovementResponse.model_validate(movement)

    async def create(
        self,
        data: StockMovementCreate,
    ) -> StockMovementResponse:
        product = await self.repository.get_product_for_update(data.product_id)

        if product is None:
            raise StockMovementProductNotFoundError

        validate_unit_quantity(
            product.unit_of_measure,
            data.quantity,
        )

        if data.movement_type == MovementType.ENTRY:
            product.quantity += data.quantity

        elif data.movement_type == MovementType.EXIT:
            if product.quantity < data.quantity:
                raise InsufficientStockError

            product.quantity -= data.quantity

        movement = StockMovement(
            product_id=data.product_id,
            product_name=product.name,
            user_id=self.user_id,
            movement_type=data.movement_type.value,
            quantity=data.quantity,
            reason=data.reason.value,
        )

        movement = await self.repository.create(movement)

        return self._to_response(movement)

    async def get_by_id(
        self,
        movement_id: int,
    ) -> StockMovementResponse:
        movement = await self.repository.get_by_id(movement_id)

        if movement is None:
            raise StockMovementNotFoundError

        return self._to_response(movement)

    async def get_all(self) -> list[StockMovementResponse]:
        movements = await self.repository.get_all()

        return [self._to_response(movement) for movement in movements]

    async def get_by_product(
        self,
        product_id: int,
    ) -> list[StockMovementResponse]:
        if not await self.repository.product_exists(product_id):
            raise StockMovementProductNotFoundError

        movements = await self.repository.get_by_product(product_id)

        return [self._to_response(movement) for movement in movements]
