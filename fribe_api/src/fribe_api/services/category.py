from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.core.exceptions.category import (
    CategoryNotFoundError,
)
from fribe_api.models.category import Category
from fribe_api.repositories.category import CategoryRepository
from fribe_api.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = CategoryRepository(session)

    async def create(self, data: CategoryCreate) -> Category:
        category = Category(**data.model_dump())

        return await self.repository.create(category)

    async def get_by_id(self, category_id: int) -> Category:
        category = await self.repository.get_by_id(category_id)

        if category is None:
            raise CategoryNotFoundError

        return category

    async def get_all(self, skip: int) -> list[Category]:
        return await self.repository.get_all(skip)

    async def update(self, category_id: int, data: CategoryUpdate) -> Category:
        category = await self.get_by_id(category_id)

        update_data = data.model_dump(exclude_unset=True)

        new_name = update_data.get("name")

        if new_name is None or new_name == category.name:
            return category

        category.name = new_name

        return await self.repository.update(category)

    async def delete(self, category_id: int) -> None:
        category = await self.get_by_id(category_id)

        await self.repository.delete(category)
