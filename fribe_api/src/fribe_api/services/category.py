from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.models.category import Category
from fribe_api.schemas.category import CategoryCreate, CategoryUpdate


class CategoryNotFoundError(Exception):
    """Raised when a category is not found"""


class CategoryAlreadyExistsError(Exception):
    """Raised when a category already exists"""


class CategoryInUseError(Exception):
    """Raised when a category is already in use"""


class CategoryService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _is_duplicate_name_error(exc: IntegrityError) -> bool:
        original_error = exc.orig

        while original_error is not None:
            sqlstate = getattr(original_error, "sqlstate", None)
            constraint = getattr(
                original_error,
                "constraint_name",
                None,
            )

            if sqlstate == "23505" and constraint == "categories_name_key":
                return True

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return False

    async def create(self, data: CategoryCreate) -> Category:
        category = Category(**data.model_dump())

        try:
            self.session.add(category)
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_duplicate_name_error(exc):
                raise CategoryAlreadyExistsError(
                    "A category with this name already exists"
                ) from exc
            raise

        return category

    async def get_by_id(self, category_id: int) -> Category:
        result = await self.session.execute(
            select(Category).where(Category.id == category_id)
        )

        category = result.scalar_one_or_none()

        if category is None:
            raise CategoryNotFoundError("Category not found")

        return category

    async def get_all(self) -> list[Category]:
        result = await self.session.execute(
            select(Category).order_by(Category.name)
        )

        return list(result.scalars().all())

    async def update(self, category_id: int, data: CategoryUpdate) -> Category:
        category = await self.get_by_id(category_id)

        update_data = data.model_dump(exclude_unset=True)

        new_name = update_data.get("name")

        if new_name is None or new_name == category.name:
            return category

        category.name = new_name

        try:
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_duplicate_name_error(exc):
                raise CategoryAlreadyExistsError(
                    "A category with this name already exists"
                ) from exc
            raise

        return category

    async def delete(self, category_id: int) -> None:
        category = await self.get_by_id(category_id)

        try:
            await self.session.delete(category)
            await self.session.flush()
        except IntegrityError as exc:
            raise CategoryInUseError(
                "It is not possible to delete a category that has associated products."
            ) from exc
