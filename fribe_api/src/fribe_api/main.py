from contextlib import asynccontextmanager

from fastapi import FastAPI

from fribe_api.database.dependencies import AsyncSessionLocal, engine
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.services.role import RoleService


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with UnitOfWork(AsyncSessionLocal) as uow:
        role_service = RoleService(uow.session)
        await role_service.set_standards_roles()
    yield
    await engine.dispose()


app = FastAPI(title="Fribe API", lifespan=lifespan)
