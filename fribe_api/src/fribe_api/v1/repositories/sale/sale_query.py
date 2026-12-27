from sqlalchemy import desc, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.schemas.sale import (
    SaleCursor,
    SalePageFilters,
    SaleRepositoryPage,
)


class SaleQueryRepository:
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _sale_relationships():
        return (
            selectinload(Sale.items),
            selectinload(Sale.payments),
            joinedload(Sale.user),
            joinedload(Sale.customer),
        )

    def _base_query(self, user_id: int):
        return (
            select(Sale)
            .where(Sale.user_id == user_id)
            .options(*self._sale_relationships())
        )

    async def get_by_id(self, sale_id: int, user_id: int) -> Sale | None:
        result = await self.session.execute(
            self._base_query(user_id).where(Sale.id == sale_id)
        )

        return result.scalar_one_or_none()

    async def get_by_idempotency_key(
        self, idempotency_key: str, user_id: int
    ) -> Sale | None:
        result = await self.session.execute(
            self._base_query(user_id).where(
                Sale.idempotency_key == idempotency_key
            )
        )

        return result.scalar_one_or_none()

    async def get_page(
        self,
        user_id: int,
        cursor: SaleCursor | None = None,
        limit: int = DEFAULT_PAGE_SIZE,
        filters: SalePageFilters | None = None,
    ) -> SaleRepositoryPage:
        limit = min(max(limit, 1), self.MAX_PAGE_SIZE)
        filters = filters or SalePageFilters()

        if (
            filters.start_date is not None
            and filters.end_date is not None
            and filters.start_date >= filters.end_date
        ):
            raise ValueError("Start date must be earlier than end date")

        query = self._base_query(user_id)

        if filters.customer_id is not None:
            query = query.where(Sale.customer_id == filters.customer_id)

        if filters.payment_status is not None:
            query = query.where(Sale.payment_status == filters.payment_status)

        if filters.status is not None:
            query = query.where(Sale.status == filters.status)

        if filters.cancelled is True:
            query = query.where(Sale.cancelled_at.is_not(None))
        elif filters.cancelled is False:
            query = query.where(Sale.cancelled_at.is_(None))

        if filters.start_date is not None:
            query = query.where(Sale.created_at >= filters.start_date)

        if filters.end_date is not None:
            query = query.where(Sale.created_at < filters.end_date)

        if cursor is not None:
            query = query.where(
                tuple_(Sale.created_at, Sale.id)
                < tuple_(cursor.created_at, cursor.id)
            )

        query = query.order_by(desc(Sale.created_at), desc(Sale.id)).limit(
            limit + 1
        )

        result = await self.session.execute(query)

        sales = list(result.scalars().all())

        has_more = len(sales) > limit
        items = sales[:limit]

        next_cursor = None

        if has_more and items:
            last_sale = items[-1]

            next_cursor = SaleCursor(
                created_at=last_sale.created_at, id=last_sale.id
            )

        return SaleRepositoryPage(
            items=items, next_cursor=next_cursor, has_more=has_more
        )

    async def get_sale_items(
        self, sale_id: int, user_id: int
    ) -> list[SaleItem]:
        result = await self.session.execute(
            select(SaleItem)
            .join(Sale, Sale.id == SaleItem.sale_id)
            .where(SaleItem.sale_id == sale_id, Sale.user_id == user_id)
            .options(joinedload(SaleItem.product))
            .order_by(SaleItem.product_id, SaleItem.id)
        )

        return list(result.scalars().all())

    async def get_by_id_for_admin(self, sale_id: int) -> Sale | None:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale_id)
            .options(*self._sale_relationships())
            .execution_options(populate_existing=True)
        )

        return result.scalar_one_or_none()
