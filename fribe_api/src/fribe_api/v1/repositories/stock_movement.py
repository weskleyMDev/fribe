from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from fribe_api.v1.models.product import Product
from fribe_api.v1.models.stock_movement import StockMovement


class StockMovementRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_product_for_update(
        self,
        product_id: int,
    ) -> Product | None:
        result = await self.session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        )

        return result.scalar_one_or_none()

    async def get_by_id(
        self,
        movement_id: int,
    ) -> StockMovement | None:
        result = await self.session.execute(
            select(StockMovement)
            .where(StockMovement.id == movement_id)
            .options(joinedload(StockMovement.user))
        )

        return result.scalar_one_or_none()

    async def get_all(self) -> list[StockMovement]:
        result = await self.session.execute(
            select(StockMovement)
            .options(
                joinedload(StockMovement.user),
            )
            .order_by(
                desc(StockMovement.created_at),
                desc(StockMovement.id),
            )
        )

        return list(result.scalars().all())

    async def product_exists(self, product_id: int) -> bool:
        result = await self.session.execute(
            select(Product.id).where(Product.id == product_id)
        )

        return result.scalar_one_or_none() is not None

    async def get_by_product(
        self,
        product_id: int,
    ) -> list[StockMovement]:
        result = await self.session.execute(
            select(StockMovement)
            .where(StockMovement.product_id == product_id)
            .options(joinedload(StockMovement.user))
            .order_by(
                desc(StockMovement.created_at),
                desc(StockMovement.id),
            )
        )

        return list(result.scalars().all())

    async def create(
        self,
        movement: StockMovement,
    ) -> StockMovement:
        self.session.add(movement)
        await self.session.flush()
        await self.session.refresh(
            movement,
            attribute_names=["user"],
        )

        return movement
