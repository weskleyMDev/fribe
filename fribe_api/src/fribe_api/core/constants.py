from fribe_api.enums.role import RoleType
from fribe_api.schemas.role import RoleCreate

DEFAULT_RESULT_LIMIT = 10

DEFAULT_ROLES: list[RoleCreate] = [
    RoleCreate(name=RoleType.ADMIN, description="System Administrator"),
    RoleCreate(name=RoleType.USER, description="Regular User"),
]
