from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.sale import (
    SaleByIdempotencyKeyNotFoundError,
    SaleByIdNotFoundError,
)
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.repositories.sale.sale_query import SaleQueryRepository
from fribe_api.v1.schemas.sale import (
    SaleCursor,
    SalePage,
    SalePageFilters,
    SaleResponse,
)


class SaleQueryService:
    def __init__(
        self,
        session: AsyncSession,
        user_id: int,
    ) -> None:
        self.repository = SaleQueryRepository(session)
        self.user_id = user_id

    @staticmethod
    def _to_response(sale: Sale) -> SaleResponse:
        return SaleResponse.model_validate(sale)

    async def get_by_id(self, sale_id: int) -> SaleResponse:
        sale = await self.repository.get_by_id(
            sale_id=sale_id,
            user_id=self.user_id,
        )

        if sale is None:
            raise SaleByIdNotFoundError(sale_id)

        return self._to_response(sale)

    async def get_by_idempotency_key(
        self,
        idempotency_key: str,
    ) -> SaleResponse:
        sale = await self.repository.get_by_idempotency_key(
            idempotency_key=idempotency_key,
            user_id=self.user_id,
        )

        if sale is None:
            raise SaleByIdempotencyKeyNotFoundError(idempotency_key)

        return self._to_response(sale)

    async def get_sale_page(
        self,
        cursor: SaleCursor | None = None,
        limit: int = 20,
        filters: SalePageFilters | None = None,
    ) -> SalePage:
        page = await self.repository.get_page(
            user_id=self.user_id, cursor=cursor, limit=limit, filters=filters
        )

        return SalePage(
            items=[self._to_response(sale) for sale in page.items],
            next_cursor=page.next_cursor.encode()
            if page.next_cursor
            else None,
            has_more=page.has_more,
        )

    async def get_sale_items(
        self,
        sale_id: int,
    ) -> list[SaleItem]:
        sale = await self.repository.get_by_id(
            sale_id=sale_id,
            user_id=self.user_id,
        )

        if sale is None:
            raise SaleByIdNotFoundError(sale_id)

        return await self.repository.get_sale_items(
            sale_id=sale_id,
            user_id=self.user_id,
        )
