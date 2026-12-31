from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.core.exceptions.product import (
    ProductCategoryNotFoundError,
)
from fribe_api.v1.models.category import Category
from fribe_api.v1.models.product import Product
from fribe_api.v1.repositories.integrity_error_details import (
    get_integrity_error_details,
)


class ProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @classmethod
    def _is_category_not_found_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = get_integrity_error_details(exc)

        return (
            sqlstate == "23503" and constraint == "products_category_id_fkey"
        )

    async def get_by_id(self, product_id: int) -> Product | None:
        result = await self.session.execute(
            select(Product)
            .where(Product.id == product_id)
            .options(joinedload(Product.category))
        )

        return result.scalar_one_or_none()

    async def get_by_id_for_update(
        self,
        product_id: int,
    ) -> Product | None:
        result = await self.session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        )

        return result.scalar_one_or_none()

    async def get_by_sku(self, sku: str) -> Product | None:
        result = await self.session.execute(
            select(Product)
            .where(Product.sku == sku)
            .options(joinedload(Product.category))
        )

        return result.scalar_one_or_none()

    async def get_all(self, skip: int) -> list[Product]:
        result = await self.session.execute(
            select(Product)
            .options(joinedload(Product.category))
            .order_by(func.lower(Product.name), Product.id)
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def search_by_name(self, name: str, skip: int) -> list[Product]:
        result = await self.session.execute(
            select(Product)
            .where(Product.name.ilike(f"%{name}%"))
            .options(joinedload(Product.category))
            .order_by(func.lower(Product.name), Product.id)
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def category_exists(self, category_id: int) -> bool:
        result = await self.session.execute(
            select(Category.id).where(Category.id == category_id)
        )

        return result.scalar_one_or_none() is not None

    async def create(self, product: Product) -> Product:
        self.session.add(product)

        try:
            await self.session.flush()
            await self.session.refresh(
                product,
                attribute_names=["category"],
            )
        except IntegrityError as exc:
            if self._is_category_not_found_error(exc):
                raise ProductCategoryNotFoundError from exc
            raise

        return product

    async def update(self, product: Product) -> Product:
        try:
            await self.session.flush()
            await self.session.refresh(
                product,
                attribute_names=["updated_at", "category"],
            )
        except IntegrityError as exc:
            if self._is_category_not_found_error(exc):
                raise ProductCategoryNotFoundError from exc
            raise

        return product

    async def delete(self, product: Product) -> None:
        await self.session.delete(product)
        await self.session.flush()
