from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.constants import DEFAULT_ROLES
from fribe_api.v1.core.exceptions.role import RoleNotFoundError
from fribe_api.v1.models.role import Role
from fribe_api.v1.repositories.role import RoleRepository
from fribe_api.v1.schemas.role import RoleResponse


class RoleService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = RoleRepository(session)

    @staticmethod
    def _to_response(role: Role) -> RoleResponse:
        return RoleResponse.model_validate(role)

    async def get_role_by_name(self, name: str) -> RoleResponse:
        role = await self.repository.get_by_name(name)

        if role is None:
            raise RoleNotFoundError(name)

        return self._to_response(role)

    async def get_all(self, skip: int) -> list[RoleResponse]:
        roles = await self.repository.get_all(skip)

        return [self._to_response(role) for role in roles]

    async def set_standards_roles(self) -> None:

        await self.repository.set_standards_roles(DEFAULT_ROLES)
