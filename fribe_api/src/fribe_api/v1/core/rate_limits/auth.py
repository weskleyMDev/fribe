from fribe_api.v1.core.constants import (
    LIST_SESSIONS_RATE_LIMIT,
    LOGIN_RATE_LIMIT,
    LOGOUT_RATE_LIMIT,
    RATE_LIMIT_WINDOW_SECONDS,
    REVOKE_ALL_SESSIONS_RATE_LIMIT,
    REVOKE_SESSION_RATE_LIMIT,
)
from fribe_api.v1.core.rate_limit import rate_limit_by_ip, rate_limit_by_user


def login_rate_limit():
    return rate_limit_by_ip(
        scope="login",
        limit=LOGIN_RATE_LIMIT,
        window_seconds=RATE_LIMIT_WINDOW_SECONDS,
    )


def logout_rate_limit():
    return rate_limit_by_user(
        scope="logout",
        limit=LOGOUT_RATE_LIMIT,
        window_seconds=RATE_LIMIT_WINDOW_SECONDS,
    )


def list_sessions_rate_limit():
    return rate_limit_by_user(
        scope="list_sessions",
        limit=LIST_SESSIONS_RATE_LIMIT,
        window_seconds=RATE_LIMIT_WINDOW_SECONDS,
    )


def revoke_session_rate_limit():
    return rate_limit_by_user(
        scope="revoke_session",
        limit=REVOKE_SESSION_RATE_LIMIT,
        window_seconds=RATE_LIMIT_WINDOW_SECONDS,
    )


revoke_all_sessions_rate_limit = rate_limit_by_user(
    scope="revoke_all_sessions",
    limit=REVOKE_ALL_SESSIONS_RATE_LIMIT,
    window_seconds=RATE_LIMIT_WINDOW_SECONDS,
)
