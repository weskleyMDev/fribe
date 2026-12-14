from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.models.role import Role
from fribe_api.v1.schemas.role import RoleCreate


class RoleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_name(self, name: str) -> Role | None:
        result = await self.session.execute(
            select(Role).where(Role.name == name)
        )

        return result.scalar_one_or_none()

    async def get_all(self, skip: int) -> list[Role]:
        result = await self.session.execute(
            select(Role)
            .order_by(func.lower(Role.name), Role.id)
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def set_standards_roles(
        self, default_roles: list[RoleCreate]
    ) -> None:
        statement = (
            insert(Role)
            .values([role.model_dump(mode="json") for role in default_roles])
            .on_conflict_do_nothing(index_elements=[Role.name])
        )

        await self.session.execute(statement)
