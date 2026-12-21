from decimal import Decimal

from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.schemas.role import RoleCreate

DEFAULT_RESULT_LIMIT = 10

DEFAULT_ROLES: list[RoleCreate] = [
    RoleCreate(name=RoleType.ADMIN, description="System Administrator"),
    RoleCreate(name=RoleType.USER, description="Regular User"),
]

TOKEN_URL = "/api/v1/auth/login"

MIN_LENGTH = 2
MAX_INT = 2_147_483_647
MAX_SESSION = 3
TEST_SESSIONS_REJECTED = 7
MAX_TEST_TTL = 900

CENT = Decimal("0.01")
ZERO: Decimal = Decimal("0.00")

RATE_LIMIT = 100
WINDOW_SECONDS = 60
LOGIN_RATE_LIMIT = 5
LOGOUT_RATE_LIMIT = 10
LIST_SESSIONS_RATE_LIMIT = 30
REVOKE_SESSION_RATE_LIMIT = 10
REVOKE_ALL_SESSIONS_RATE_LIMIT = 5

RATE_LIMIT_WINDOW_SECONDS = 60
