from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware import Middleware

from fribe_api.v1.core.exceptions.base import BaseError
from fribe_api.v1.database.dependencies import AsyncSessionLocal, engine
from fribe_api.v1.database.settings import settings
from fribe_api.v1.infrastructure.redis import RedisConnection
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.middleware.rate_limit import rate_limit_middleware
from fribe_api.v1.router import api_router
from fribe_api.v1.schemas.error_response import ErrorResponse
from fribe_api.v1.schemas.user import UserCreate
from fribe_api.v1.services.role import RoleService
from fribe_api.v1.services.user import UserService


@asynccontextmanager
async def lifespan(app_: FastAPI):
    redis_connection = RedisConnection()
    try:
        await redis_connection.connect()
        app_.state.redis = redis_connection.client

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

    finally:
        await redis_connection.disconnect()
        await engine.dispose()


app = FastAPI(
    title="Fribe API",
    version="1.0.0",
    lifespan=lifespan,
    middleware=[
        Middleware(
            CORSMiddleware,
            allow_origins=[settings.FRONTEND_ORIGIN],
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
            allow_headers=[
                "Accept",
                "Authorization",
                "Content-Type",
                "X-CSRF-Token",
            ],
        )
    ],
)

app.middleware("http")(rate_limit_middleware)
app.include_router(api_router, prefix="/api/v1")


@app.exception_handler(BaseError)
async def app_error_handler(request: Request, exc: BaseError):
    response = ErrorResponse(
        error=exc.error,
        error_type=exc.error_type,
        message=exc.message,
        path=f"{request.method} {request.url.path}",
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump(exclude_none=True),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    errors = exc.errors()
    response = ErrorResponse(
        error="VALIDATION_ERROR",
        error_type=errors[0]["type"].upper()
        if errors
        else "VALIDATION_ERROR_TYPE",
        message=errors[0]["msg"] if errors else "Validation error",
        path=f"{request.method} {request.url.path}",
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=response.model_dump(exclude_none=True),
    )
