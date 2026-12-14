from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.core.exceptions.category import (
    CategoryAlreadyExistsError,
    CategoryInUseError,
)
from fribe_api.v1.models.category import Category


class CategoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _is_duplicate_name_error(exc: IntegrityError) -> bool:
        original_error = exc.orig

        while original_error is not None:
            sqlstate = getattr(original_error, "sqlstate", None)
            constraint = getattr(original_error, "constraint_name", None)

            if sqlstate == "23505" and constraint == "categories_name_key":
                return True

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return False

    @staticmethod
    def _is_category_in_use_error(exc: IntegrityError) -> bool:
        original_error = exc.orig

        while original_error is not None:
            sqlstate = getattr(original_error, "sqlstate", None)
            constraint = getattr(original_error, "constraint_name", None)

            if (
                sqlstate == "23503"
                and constraint == "products_category_id_fkey"
            ):
                return True

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return False

    async def create(self, category: Category) -> Category:
        try:
            self.session.add(category)
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_duplicate_name_error(exc):
                raise CategoryAlreadyExistsError from exc
            raise

        return category

    async def get_by_id(self, category_id: int) -> Category | None:
        result = await self.session.execute(
            select(Category).where(Category.id == category_id)
        )

        return result.scalar_one_or_none()

    async def get_all(self, skip: int) -> list[Category]:
        result = await self.session.execute(
            select(Category)
            .order_by(Category.name, Category.id)
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def update(self, category: Category) -> Category:
        try:
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_duplicate_name_error(exc):
                raise CategoryAlreadyExistsError from exc
            raise

        return category

    async def delete(self, category: Category) -> None:
        await self.session.delete(category)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_category_in_use_error(exc):
                raise CategoryInUseError from exc
            raise
