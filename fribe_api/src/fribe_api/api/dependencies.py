from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends

from fribe_api.core.dependencies import CurrentUserDep
from fribe_api.database.dependencies import AsyncSessionLocal
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.services.auth import AuthenticateUser
from fribe_api.services.category import CategoryService
from fribe_api.services.product import ProductService
from fribe_api.services.role import RoleService
from fribe_api.services.user import UserService


async def get_uow() -> AsyncGenerator[UnitOfWork]:
    async with UnitOfWork(AsyncSessionLocal) as uow:
        yield uow


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_uow, scope="function")]


def get_category_service(uow: UnitOfWorkDep) -> CategoryService:
    return CategoryService(uow.session)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]


def get_role_service(uow: UnitOfWorkDep) -> RoleService:
    return RoleService(uow.session)


RoleServiceDep = Annotated[RoleService, Depends(get_role_service)]


def get_user_service(uow: UnitOfWorkDep) -> UserService:
    return UserService(uow.session)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_authenticate_user(user_service: UserServiceDep) -> AuthenticateUser:
    return AuthenticateUser(user_service)


AuthenticateUserDep = Annotated[
    AuthenticateUser, Depends(get_authenticate_user)
]


def get_product_service(
    uow: UnitOfWorkDep, current_user: CurrentUserDep
) -> ProductService:
    return ProductService(uow.session, current_user.id)


ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
