from decimal import Decimal
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from fribe_api.v1.core.constants import ZERO
from fribe_api.v1.enums.sale_payment_status import SalePaymentStatus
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

    async def get_reserved_payment_amount(
        self,
        sale_id: int,
    ) -> Decimal:
        result = await self.session.execute(
            select(func.coalesce(func.sum(SalePayment.amount), ZERO)).where(
                SalePayment.sale_id == sale_id,
                SalePayment.status.in_(
                    [
                        SalePaymentStatus.PENDING.value,
                        SalePaymentStatus.CONFIRMED.value,
                    ]
                ),
            )
        )

        return result.scalar_one()

    async def get_payment_by_id(
        self,
        payment_id: int,
        sale_id: int,
    ) -> SalePayment | None:
        result = await self.session.execute(
            select(SalePayment)
            .where(
                SalePayment.id == payment_id,
                SalePayment.sale_id == sale_id,
            )
            .execution_options(populate_existing=True)
        )

        return result.scalar_one_or_none()

    async def get_by_id_for_admin_update(
        self,
        sale_id: int,
    ) -> Sale | None:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        return result.scalar_one_or_none()

    async def get_payment_with_sale(
        self,
        payment_id: int,
    ) -> SalePayment | None:
        result = await self.session.execute(
            select(SalePayment)
            .where(SalePayment.id == payment_id)
            .options(joinedload(SalePayment.sale))
        )

        return result.scalar_one_or_none()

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
