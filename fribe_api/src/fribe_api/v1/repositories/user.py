from pydantic import SecretStr
from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.core.exceptions.user import (
    UserAlreadyExistsError,
    UserInUseError,
)
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.user import User
from fribe_api.v1.repositories.integrity_error_details import (
    get_integrity_error_details,
)


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @classmethod
    def _is_duplicate_email_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = get_integrity_error_details(exc)

        return sqlstate == "23505" and constraint == "users_email_key"

    @classmethod
    def _is_user_in_use_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = get_integrity_error_details(exc)

        return sqlstate == "23503" and constraint in {
            "sales_user_id_fkey",
            "stock_movements_user_id_fkey",
        }

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.id == user_id)
        )

        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.email == email)
        )

        return result.scalar_one_or_none()

    async def get_auth_data_by_email(
        self, email: str
    ) -> tuple[int, str, str, SecretStr] | None:
        result = await self.session.execute(
            select(User.id, User.name, User.email, User.password).where(
                User.email == email
            )
        )

        row = result.one_or_none()

        if row is None:
            return None

        return row.id, row.name, row.email, SecretStr(row.password)

    async def get_all(self, skip: int) -> list[User]:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.role.has(Role.name != RoleType.ADMIN))
            .order_by(func.lower(User.name), User.id)
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def create(self, user: User) -> User:
        try:
            self.session.add(user)
            await self.session.flush()
            await self.session.refresh(user, attribute_names=["role"])
        except IntegrityError as exc:
            if self._is_duplicate_email_error(exc):
                raise UserAlreadyExistsError from exc
            raise

        return user

    async def update(self, user: User) -> User:
        try:
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_duplicate_email_error(exc):
                raise UserAlreadyExistsError from exc
            raise

        return user

    async def update_password(self, user: User) -> None:
        await self.session.flush()

    async def update_password_hash(self, user_id: int, new_hash: str) -> None:
        await self.session.execute(
            update(User).where(User.id == user_id).values(password=new_hash)
        )

        await self.session.flush()

    async def delete(self, user: User) -> None:
        try:
            await self.session.delete(user)
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_user_in_use_error(exc):
                raise UserInUseError from exc
            raise

    async def get_role_id_by_name(self, name: str) -> int | None:
        result = await self.session.execute(
            select(Role.id).where(Role.name == name)
        )

        return result.scalar_one_or_none()

    async def set_default_admin(
        self, name: str, email: str, password: str, role_id: int
    ) -> None:
        statement = (
            insert(User).values(
                name=name, email=email, password=password, role_id=role_id
            )
        ).on_conflict_do_nothing(index_elements=[User.email])

        await self.session.execute(statement)
