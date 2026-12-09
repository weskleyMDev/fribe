from contextlib import asynccontextmanager

from fastapi import FastAPI

from fribe_api.database.dependencies import AsyncSessionLocal, engine
from fribe_api.database.settings import settings
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.routes.auth import router as login_router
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
            )
        )
    yield
    await engine.dispose()


app = FastAPI(title="Fribe API", lifespan=lifespan)
app.include_router(login_router)
app.include_router(user_router)
