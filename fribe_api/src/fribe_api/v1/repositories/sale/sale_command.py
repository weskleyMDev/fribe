from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.models.product import Product
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.models.stock_movement import StockMovement
from fribe_api.v1.repositories.integrity_error_details import (
    get_integrity_error_details,
)


class SaleCommandRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _is_duplicate_idempotency_key_error(exc: IntegrityError) -> bool:
        sqlstate, constraint = get_integrity_error_details(exc)

        return sqlstate == "23505" and constraint == "uq_sale_idempotency_key"

    async def _get_by_idempotency_key(
        self, idempotency_key: str
    ) -> Sale | None:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.idempotency_key == idempotency_key)
            .execution_options(populate_existing=True)
        )

        return result.scalar_one_or_none()

    async def create(self, sale: Sale) -> tuple[Sale, bool]:
        if not sale.idempotency_key:
            sale.idempotency_key = str(uuid4())

        try:
            async with self.session.begin_nested():
                self.session.add(sale)
                await self.session.flush()

            return sale, True

        except IntegrityError as exc:
            if not self._is_duplicate_idempotency_key_error(exc):
                raise

            existing_sale = await self._get_by_idempotency_key(
                sale.idempotency_key
            )

            if existing_sale is None:
                raise

            return existing_sale, False

    async def get_by_id_for_update(
        self, sale_id: int, user_id: int
    ) -> Sale | None:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale_id, Sale.user_id == user_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        return result.scalar_one_or_none()

    async def get_products_for_update(
        self, product_ids: list[int]
    ) -> list[Product]:
        if not product_ids:
            return []

        unique_ids = sorted(set(product_ids))

        result = await self.session.execute(
            select(Product)
            .where(Product.id.in_(unique_ids))
            .order_by(Product.id)
            .with_for_update()
        )

        return list(result.scalars().all())

    async def get_sale_items(self, sale_id: int) -> list[SaleItem]:
        result = await self.session.execute(
            select(SaleItem)
            .where(SaleItem.sale_id == sale_id)
            .order_by(SaleItem.product_id, SaleItem.id)
        )

        return list(result.scalars().all())

    def add_item(self, item: SaleItem) -> SaleItem:
        self.session.add(item)
        return item

    def add_payment(self, payment: SalePayment) -> SalePayment:
        self.session.add(payment)
        return payment

    def add_stock_movement(self, movement: StockMovement) -> StockMovement:
        self.session.add(movement)
        return movement

    async def flush(self) -> None:
        await self.session.flush()
