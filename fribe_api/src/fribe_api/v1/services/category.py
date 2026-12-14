from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.category import (
    CategoryNotFoundError,
)
from fribe_api.v1.models.category import Category
from fribe_api.v1.repositories.category import CategoryRepository
from fribe_api.v1.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
)


class CategoryService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = CategoryRepository(session)

    @staticmethod
    def _to_response(category: Category) -> CategoryResponse:
        return CategoryResponse.model_validate(category)

    async def create(self, data: CategoryCreate) -> CategoryResponse:
        category = Category(**data.model_dump())

        category = await self.repository.create(category)

        return self._to_response(category)

    async def get_by_id(self, category_id: int) -> CategoryResponse:
        category = await self.repository.get_by_id(category_id)

        if category is None:
            raise CategoryNotFoundError

        return self._to_response(category)

    async def get_all(self, skip: int) -> list[CategoryResponse]:
        categories = await self.repository.get_all(skip)

        return [self._to_response(category) for category in categories]

    async def update(
        self, category_id: int, data: CategoryUpdate
    ) -> CategoryResponse:
        category = await self.repository.get_by_id(category_id)

        if category is None:
            raise CategoryNotFoundError

        update_data = data.model_dump(exclude_unset=True)

        new_name = update_data.get("name")

        if new_name is None or new_name == category.name:
            return self._to_response(category)

        category.name = new_name

        category = await self.repository.update(category)

        return self._to_response(category)

    async def delete(self, category_id: int) -> None:
        category = await self.repository.get_by_id(category_id)

        if category is None:
            raise CategoryNotFoundError

        await self.repository.delete(category)
