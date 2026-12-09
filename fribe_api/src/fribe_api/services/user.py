from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from fribe_api.core.exceptions.user import (
    AdminRoleNotFoundError,
    CannotDeleteAdminError,
    InvalidCurrentPasswordError,
    UserAlreadyExistsError,
    UserByEmailNotFoundError,
    UserByIdNotFoundError,
    UserInUseError,
    UserRoleNotFoundError,
)
from fribe_api.core.secutiry import hash_password, verify_password
from fribe_api.models.role import Role, RoleType
from fribe_api.models.user import User
from fribe_api.schemas.user import UserCreate, UserPasswordUpdate, UserUpdate


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: UserCreate) -> User:
        result = await self.session.execute(
            select(User).where(User.email == data.email)
        )

        if result.scalar_one_or_none() is not None:
            raise UserAlreadyExistsError

        role = await self.session.execute(
            select(Role.id).where(Role.name == RoleType.USER)
        )

        user_role_id = role.scalar_one_or_none()

        if user_role_id is None:
            raise UserRoleNotFoundError

        user = User(
            name=data.name,
            email=data.email,
            password=hash_password(data.password),
            role_id=user_role_id,
        )

        self.session.add(user)
        await self.session.flush()

        await self.session.refresh(
            user,
            attribute_names=["role"],
        )

        return user

    async def get_by_id(self, user_id: int) -> User:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.id == user_id)
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise UserByIdNotFoundError(user_id)

        return user

    async def get_by_email(self, email: str) -> User:
        result = await self.session.execute(
            select(User).where(User.email == email)
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise UserByEmailNotFoundError(email)

        return user

    async def get_all(self) -> list[User]:
        result = await self.session.execute(
            select(User)
            .options(selectinload(User.role))
            .where(User.role.has(Role.name != RoleType.ADMIN))
            .order_by(func.lower(User.name), User.name)
        )

        return list(result.scalars().all())

    async def update(
        self,
        user_id: int,
        data: UserUpdate,
    ) -> User:
        user = await self.get_by_id(user_id)

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return user

        new_email = update_data.get("email")

        if new_email is not None and new_email != user.email:
            result = await self.session.execute(
                select(User).where(
                    User.email == new_email,
                    User.id != user_id,
                )
            )

            if result.scalar_one_or_none() is not None:
                raise UserAlreadyExistsError

        for field, value in update_data.items():
            setattr(user, field, value)

        await self.session.flush()

        return user

    async def update_password(
        self,
        user_id: int,
        data: UserPasswordUpdate,
    ) -> None:
        user = await self.get_by_id(user_id)

        if not verify_password(data.old_password, user.password):
            raise InvalidCurrentPasswordError

        user.password = hash_password(data.new_password)

        await self.session.flush()

    async def delete(self, user_id: int) -> None:
        user = await self.get_by_id(user_id)

        if user.role.name == RoleType.ADMIN:
            raise CannotDeleteAdminError

        try:
            await self.session.delete(user)
            await self.session.flush()

        except IntegrityError as exc:
            raise UserInUseError from exc

    async def set_default_admin(self, data: UserCreate) -> None:
        result = await self.session.execute(
            select(Role.id).where(Role.name == RoleType.ADMIN)
        )

        admin_role_id = result.scalar_one_or_none()

        if admin_role_id is None:
            raise AdminRoleNotFoundError

        result = await self.session.execute(
            select(User).where(User.email == data.email)
        )

        existing_user = result.scalar_one_or_none()

        if existing_user is not None:
            if existing_user.role_id != admin_role_id:
                raise UserAlreadyExistsError
            return

        statement = (
            insert(User)
            .values(
                name=data.name,
                email=data.email,
                password=hash_password(data.password),
                role_id=admin_role_id,
            )
            .on_conflict_do_nothing(index_elements=[User.email])
        )

        await self.session.execute(statement)
