from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from fribe_api.core.exceptions.base import BaseError
from fribe_api.database.dependencies import AsyncSessionLocal, engine
from fribe_api.database.settings import settings
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.routes.admin.audit_log import router as admin_audit_router
from fribe_api.routes.admin.category import router as admin_category_router
from fribe_api.routes.admin.product import router as admin_product_router
from fribe_api.routes.admin.sale import router as admin_sale_router
from fribe_api.routes.admin.stock_movement import (
    router as admin_stock_movement_router,
)
from fribe_api.routes.admin.user import router as admin_user_router
from fribe_api.routes.auth import router as login_router
from fribe_api.routes.customer import router as customer_router
from fribe_api.routes.sale import router as sale_router
from fribe_api.routes.user import router as user_router
from fribe_api.schemas.user import UserCreate
from fribe_api.services.role import RoleService
from fribe_api.services.user import UserService


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with UnitOfWork(AsyncSessionLocal) as uow:
        role_service = RoleService(uow.session)
        await role_service.set_standards_roles()

        user_service = UserService(uow.session)
        await user_service.set_default_admin(
            UserCreate(
                name=settings.ADMIN_NAME,
                email=settings.ADMIN_EMAIL,
                password=settings.ADMIN_PASSWORD,
                confirm_password=settings.ADMIN_PASSWORD,
            )
        )
    yield
    await engine.dispose()


app = FastAPI(title="Fribe API", lifespan=lifespan)
app.include_router(login_router, include_in_schema=False)
app.include_router(user_router)
app.include_router(admin_user_router)
app.include_router(admin_category_router)
app.include_router(admin_product_router)
app.include_router(admin_audit_router)
app.include_router(admin_stock_movement_router)
app.include_router(sale_router)
app.include_router(customer_router)
app.include_router(admin_sale_router)


@app.exception_handler(BaseError)
async def app_error_handler(request: Request, exc: BaseError):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_type,
            "message": exc.message,
            "path": request.url.path,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request, exc: RequestValidationError
):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": [error["msg"] for error in exc.errors()]},
    )
