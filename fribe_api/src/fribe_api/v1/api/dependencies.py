from typing import Annotated

from fastapi import Depends

from fribe_api.v1.api.shared_dependencies import (
    SessionServiceDep,
    UserServiceDep,
)
from fribe_api.v1.core.dependencies import CurrentUserDep
from fribe_api.v1.database.dependencies import UnitOfWorkDep
from fribe_api.v1.services.audit_log import AuditLogService
from fribe_api.v1.services.auth import AuthenticateUser
from fribe_api.v1.services.category import CategoryService
from fribe_api.v1.services.customer import CustomerService
from fribe_api.v1.services.product import ProductService
from fribe_api.v1.services.role import RoleService
from fribe_api.v1.services.sale.sale_command import SaleCommandService
from fribe_api.v1.services.sale.sale_query import SaleQueryService
from fribe_api.v1.services.sale.sale_report import SaleReportService
from fribe_api.v1.services.stock_movement import StockMovementService


def get_category_service(uow: UnitOfWorkDep) -> CategoryService:
    return CategoryService(uow.session)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]


def get_role_service(uow: UnitOfWorkDep) -> RoleService:
    return RoleService(uow.session)


RoleServiceDep = Annotated[RoleService, Depends(get_role_service)]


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


def get_sale_command_service(uow: UnitOfWorkDep, current_user: CurrentUserDep):
    return SaleCommandService(uow.session, current_user.id)


SaleCommandServiceDep = Annotated[
    SaleCommandService, Depends(get_sale_command_service)
]


def get_sale_query_service(uow: UnitOfWorkDep, current_user: CurrentUserDep):
    return SaleQueryService(uow.session, current_user.id)


SaleQueryServiceDep = Annotated[
    SaleQueryService, Depends(get_sale_query_service)
]


def get_customer_service(uow: UnitOfWorkDep) -> CustomerService:
    return CustomerService(uow.session)


CustomerServiceDep = Annotated[CustomerService, Depends(get_customer_service)]


def get_authenticate_user(
    user_service: UserServiceDep, session_service: SessionServiceDep
) -> AuthenticateUser:
    return AuthenticateUser(user_service, session_service)


AuthenticateUserDep = Annotated[
    AuthenticateUser, Depends(get_authenticate_user)
]


def get_sale_report_service(uow: UnitOfWorkDep) -> SaleReportService:
    return SaleReportService(uow.session)


SaleReportServiceDep = Annotated[
    SaleReportService, Depends(get_sale_report_service)
]
