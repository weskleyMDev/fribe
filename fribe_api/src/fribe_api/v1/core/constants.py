from decimal import Decimal

from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.schemas.role import RoleCreate

DEFAULT_RESULT_LIMIT = 10

DEFAULT_ROLES: list[RoleCreate] = [
    RoleCreate(name=RoleType.ADMIN, description="System Administrator"),
    RoleCreate(name=RoleType.USER, description="Regular User"),
]

TOKEN_URL = "/api/v1/auth/login"

MAX_INT = 2_147_483_647

CENT = Decimal("0.01")
ZERO = Decimal("0.00")

RATE_LIMIT = 100
WINDOW_SECONDS = 60

INCREMENT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return count
"""
