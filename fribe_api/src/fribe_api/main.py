from contextlib import asynccontextmanager

from fastapi import FastAPI

from fribe_api.database.dependencies import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title="Fribe API", lifespan=lifespan)
