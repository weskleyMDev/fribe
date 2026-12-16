from fribe_api.v1.core.constants import (
    LOGIN_RATE_LIMIT,
    RATE_LIMIT_WINDOW_SECONDS,
)
from fribe_api.v1.core.rate_limit import rate_limit_by_ip

login_rate_limit = rate_limit_by_ip(
    scope="login",
    limit=LOGIN_RATE_LIMIT,
    window_seconds=RATE_LIMIT_WINDOW_SECONDS,
)
