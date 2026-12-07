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

    async def create(self, data: CategoryCreate) -> Category:
        category = Category(**data.model_dump())

        self.session.add(category)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            raise CategoryAlreadyExistsError(
                "A category with this name already exists"
            ) from exc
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

        if not update_data:
            return category

        if update_data.get("name") is None:
            return category

        for field, value in update_data.items():
            setattr(category, field, value)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            raise CategoryAlreadyExistsError(
                "A category with this name already exists"
            ) from exc

        return category

    async def delete(self, category_id: int) -> None:
        category = await self.get_by_id(category_id)

        await self.session.delete(category)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            raise CategoryInUseError(
                "It is not possible to delete a category that has associated products."
            ) from exc
