from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import APIKeyCookie

from fribe_api.v1.api.shared_dependencies import SessionServiceDep
from fribe_api.v1.core.exceptions.auth import AuthenticationError
from fribe_api.v1.database.settings import settings
from fribe_api.v1.schemas.session import StoredSessionData
from fribe_api.v1.services.session import is_session_valid

session_cookie_scheme = APIKeyCookie(
    name=settings.SESSION_COOKIE_ID.get_secret_value(),
    scheme_name="SessionCookie",
    description="Autenticação via cookie de sessão.",
    auto_error=False,
)


async def get_session(
    request: Request,
    session_service: SessionServiceDep,
    _: Annotated[str | None, Depends(session_cookie_scheme)],
) -> StoredSessionData:

    session_id = request.cookies.get(
        settings.SESSION_COOKIE_ID.get_secret_value()
    )

    if not session_id:
        raise AuthenticationError

    session = await session_service.get_session(session_id)

    if session is None or not is_session_valid(session):
        raise AuthenticationError

    return session


CurrentSessionDep = Annotated[StoredSessionData, Depends(get_session)]
