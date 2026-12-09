from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.models.role import Role, RoleType
from fribe_api.schemas.role import RoleCreate


class RoleAlreadyExistsError(Exception):
    """Raised when a role already exists"""


class RoleService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_role_by_name(self, name: str) -> Role | None:
        result = await self.session.execute(
            select(Role).where(Role.name == name)
        )

        return result.scalar_one_or_none()

    async def set_standards_roles(self) -> None:
        default_roles: list[RoleCreate] = [
            RoleCreate(
                name=RoleType.ADMIN, description="System Administrator"
            ),
            RoleCreate(name=RoleType.USER, description="Regular User"),
        ]

        statement = (
            insert(Role)
            .values([
                role.model_dump(mode="json")
                for role in default_roles
            ])
            .on_conflict_do_nothing(index_elements=[Role.name])
        )

        await self.session.execute(statement)
