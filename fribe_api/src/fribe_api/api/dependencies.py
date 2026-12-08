from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends

from fribe_api.database.dependencies import AsyncSessionLocal
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.services.category import CategoryService


async def get_uow() -> AsyncGenerator[UnitOfWork, None]:
    async with UnitOfWork(AsyncSessionLocal) as uow:
        yield uow

def get_category_service(uow: Annotated[UnitOfWork, Depends(get_uow)]):
    return CategoryService(uow.session)

CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]