from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis

from fribe_api.v1.database.dependencies import UnitOfWorkDep
from fribe_api.v1.services.session import SessionService
from fribe_api.v1.services.user import UserService


def get_user_service(uow: UnitOfWorkDep) -> UserService:
    return UserService(uow.session)


UserServiceDep = Annotated[
    UserService,
    Depends(get_user_service),
]


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


RedisDep = Annotated[Redis, Depends(get_redis)]


def get_session_service(redis: RedisDep) -> SessionService:
    return SessionService(redis)


SessionServiceDep = Annotated[
    SessionService,
    Depends(get_session_service),
]
