from fastapi import APIRouter, Depends

from fribe_api.v1.core.dependencies import get_current_user, require_role
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.routes.admin.audit_log import router as admin_audit_router
from fribe_api.v1.routes.admin.category import router as admin_category_router
from fribe_api.v1.routes.admin.product import router as admin_product_router
from fribe_api.v1.routes.admin.sale import router as admin_sale_router
from fribe_api.v1.routes.admin.sale_report import (
    router as admin_sale_report_router,
)
from fribe_api.v1.routes.admin.stock_movement import (
    router as admin_stock_movement_router,
)
from fribe_api.v1.routes.admin.user import router as admin_user_router
from fribe_api.v1.routes.auth import router as login_router
from fribe_api.v1.routes.customer import router as customer_router
from fribe_api.v1.routes.product import router as product_router
from fribe_api.v1.routes.sale import router as sale_router
from fribe_api.v1.routes.user import router as user_router

# ================ PUBLIC ================ #

api_router = APIRouter()

api_router.include_router(
    login_router,
    prefix="/auth",
    tags=["Authentication"],
)

# ================ AUTHENTICATED ================ #

authenticated_router = APIRouter(dependencies=[Depends(get_current_user)])

authenticated_router.include_router(
    user_router, prefix="/users", tags=["Users"]
)
authenticated_router.include_router(
    sale_router, prefix="/sales", tags=["Sales"]
)
authenticated_router.include_router(
    customer_router, prefix="/customers", tags=["Customers"]
)
authenticated_router.include_router(
    product_router, prefix="/products", tags=["Products"]
)

api_router.include_router(authenticated_router)

# ================ ADMIN ================ #

admin_router = APIRouter(
    prefix="/admin", dependencies=[Depends(require_role(RoleType.ADMIN))]
)

admin_router.include_router(
    admin_user_router, prefix="/users", tags=["Admin - Users"]
)
admin_router.include_router(
    admin_category_router, prefix="/categories", tags=["Admin - Categories"]
)
admin_router.include_router(
    admin_product_router, prefix="/products", tags=["Admin - Products"]
)
admin_router.include_router(
    admin_audit_router, prefix="/audit-logs", tags=["Admin - Audit Logs"]
)
admin_router.include_router(
    admin_stock_movement_router,
    prefix="/stock-movements",
    tags=["Admin - Stock Movements"],
)
admin_router.include_router(
    admin_sale_router, prefix="/sales", tags=["Admin - Sales"]
)
admin_router.include_router(
    admin_sale_report_router,
    prefix="/sale-reports",
    tags=["Admin - Sale Reports"],
)

api_router.include_router(admin_router)
