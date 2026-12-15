from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis

from fribe_api.v1.core.dependencies import CurrentUserDep
from fribe_api.v1.database.dependencies import UnitOfWorkDep
from fribe_api.v1.services.audit_log import AuditLogService
from fribe_api.v1.services.auth import AuthenticateUser
from fribe_api.v1.services.category import CategoryService
from fribe_api.v1.services.customer import CustomerService
from fribe_api.v1.services.product import ProductService
from fribe_api.v1.services.role import RoleService
from fribe_api.v1.services.sale import SaleService
from fribe_api.v1.services.session import SessionService
from fribe_api.v1.services.stock_movement import StockMovementService
from fribe_api.v1.services.user import UserService


def get_category_service(uow: UnitOfWorkDep) -> CategoryService:
    return CategoryService(uow.session)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]


def get_role_service(uow: UnitOfWorkDep) -> RoleService:
    return RoleService(uow.session)


RoleServiceDep = Annotated[RoleService, Depends(get_role_service)]


def get_user_service(uow: UnitOfWorkDep) -> UserService:
    return UserService(uow.session)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_product_service(
    uow: UnitOfWorkDep, current_user: CurrentUserDep
) -> ProductService:
    return ProductService(uow.session, current_user.id)


ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]


def get_auditlog_service(uow: UnitOfWorkDep) -> AuditLogService:
    return AuditLogService(uow.session)


AuditLogServiceDep = Annotated[AuditLogService, Depends(get_auditlog_service)]


def get_stock_movement_service(
    uow: UnitOfWorkDep, current_user: CurrentUserDep
):
    return StockMovementService(uow.session, current_user.id)


StockMovementServiceDep = Annotated[
    StockMovementService, Depends(get_stock_movement_service)
]


def get_sale_service(uow: UnitOfWorkDep, current_user: CurrentUserDep):
    return SaleService(uow.session, current_user.id)


SaleServiceDep = Annotated[SaleService, Depends(get_sale_service)]


def get_customer_service(uow: UnitOfWorkDep) -> CustomerService:
    return CustomerService(uow.session)


CustomerServiceDep = Annotated[CustomerService, Depends(get_customer_service)]


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


RedisDep = Annotated[Redis, Depends(get_redis)]


def get_session_service(redis: RedisDep) -> SessionService:
    return SessionService(redis)


SessionServiceDep = Annotated[SessionService, Depends(get_session_service)]


def get_authenticate_user(
    user_service: UserServiceDep, session_service: SessionServiceDep
) -> AuthenticateUser:
    return AuthenticateUser(user_service, session_service)


AuthenticateUserDep = Annotated[
    AuthenticateUser, Depends(get_authenticate_user)
]
