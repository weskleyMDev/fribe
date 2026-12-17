from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.core.exceptions.product import (
    ProductCategoryNotFoundError,
    ProductInUseError,
)
from fribe_api.v1.models.category import Category
from fribe_api.v1.models.product import Product
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.stock_movement import StockMovement


class ProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _get_integrity_error_details(
        exc: IntegrityError,
    ) -> tuple[str | None, str | None]:
        original_error = exc.orig

        sqlstate = None
        constraint = None

        while original_error is not None:
            sqlstate = (
                sqlstate
                or getattr(original_error, "sqlstate", None)
                or getattr(original_error, "pgcode", None)
            )

            constraint = constraint or getattr(
                original_error, "constraint_name", None
            )

            diag = getattr(original_error, "diag", None)

            if diag is not None:
                constraint = constraint or getattr(
                    diag, "constraint_name", None
                )

            if sqlstate is not None and constraint is not None:
                break

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return sqlstate, constraint

    @classmethod
    def _is_category_not_found_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = cls._get_integrity_error_details(exc)

        return (
            sqlstate == "23503" and constraint == "products_category_id_fkey"
        )

    @classmethod
    def _is_product_in_use_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = cls._get_integrity_error_details(exc)

        return sqlstate == "23503" and constraint in {
            "stock_movements_product_id_fkey",
            "sale_items_product_id_fkey",
        }

    async def get_by_id(self, product_id: int) -> Product | None:
        result = await self.session.execute(
            select(Product)
            .where(Product.id == product_id)
            .options(joinedload(Product.category))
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

    async def has_references(self, product_id: int) -> bool:
        movement_exists = await self.session.scalar(
            select(StockMovement.id)
            .where(StockMovement.product_id == product_id)
            .limit(1)
        )

        if movement_exists is not None:
            return True

        sale_item_exists = await self.session.scalar(
            select(SaleItem.id)
            .where(SaleItem.product_id == product_id)
            .limit(1)
        )

        return sale_item_exists is not None

    async def delete(self, product: Product) -> None:
        if await self.has_references(product.id):
            raise ProductInUseError

        await self.session.delete(product)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_product_in_use_error(exc):
                raise ProductInUseError from exc
            raise
