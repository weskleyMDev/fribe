from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends

from fribe_api.database.dependencies import AsyncSessionLocal
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.services.category import CategoryService
from fribe_api.services.role import RoleService


async def get_uow() -> AsyncGenerator[UnitOfWork]:
    async with UnitOfWork(AsyncSessionLocal) as uow:
        yield uow


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_uow)]


def get_category_service(uow: UnitOfWorkDep):
    return CategoryService(uow.session)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]


def get_role_service(uow: UnitOfWorkDep):
    return RoleService(uow.session)


RoleServiceDep = Annotated[RoleService, Depends(get_role_service)]
