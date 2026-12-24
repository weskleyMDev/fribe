from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from fribe_api.v1.models.sale import Sale

class SaleQueryRepository:
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _sale_relationships():
        return (
            selectinload(Sale.items), selectinload(Sale.payments), joinedload(Sale.user), joinedload(Sale.customer)
        )

    def _base_query(self, user_id: int):
        return (select(Sale).where(Sale.user_id == user_id).options(*self._sale_relationships()))

    async def get_by_id(self, sale_id: int, user_id: int) -> Sale | None:
        result = await self.session.execute(self._base_query(user_id).where(Sale.id == sale_id))

        return result.scalar_one_or_none()

    async def get_by_idempotency_key(self, idempotency_key: str, user_id: int) -> Sale | None:
        result = await self.session.execute(self._base_query(user_id).where(Sale.idempotency_key == idempotency_key))

        return result.scalar_one_or_none()
