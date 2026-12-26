from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.user import (
    AdminRoleNotFoundError,
    CannotDeleteAdminError,
    InvalidCurrentPasswordError,
    UserAlreadyExistsError,
    UserByEmailNotFoundError,
    UserByIdNotFoundError,
    UserRoleNotFoundError,
)
from fribe_api.v1.core.secutiry import hash_password, verify_password
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.models.user import User
from fribe_api.v1.repositories.user import UserRepository
from fribe_api.v1.schemas.user import (
    UserAuth,
    UserCreate,
    UserPasswordUpdate,
    UserResponse,
    UserUpdate,
)


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = UserRepository(session)

    @staticmethod
    def _to_response(user: User) -> UserResponse:
        return UserResponse.model_validate(user)

    async def create(self, data: UserCreate) -> UserResponse:
        if await self.repository.get_by_email(data.email):
            raise UserAlreadyExistsError

        user_role_id = await self.repository.get_role_id_by_name(RoleType.USER)

        if user_role_id is None:
            raise UserRoleNotFoundError

        user = User(
            name=data.name,
            email=data.email,
            password=hash_password(data.password.get_secret_value()),
            role_id=user_role_id,
        )

        user = await self.repository.create(user)

        return self._to_response(user)

    async def get_by_id(self, user_id: int) -> UserResponse:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserByIdNotFoundError(user_id)

        return self._to_response(user)

    async def get_by_email(self, email: str) -> UserResponse:
        user = await self.repository.get_by_email(email)

        if user is None:
            raise UserByEmailNotFoundError

        return self._to_response(user)

    async def get_all(self, skip: int) -> list[UserResponse]:
        users = await self.repository.get_all(skip)

        return [self._to_response(user) for user in users]

    async def update(
        self,
        user_id: int,
        data: UserUpdate,
    ) -> UserResponse:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserByIdNotFoundError(user_id)

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return self._to_response(user)

        new_email: str | None = update_data.get("email")

        if new_email is not None and new_email != user.email:
            existing_user = await self.repository.get_by_email(new_email)

            if existing_user is not None:
                raise UserAlreadyExistsError

        for field, value in update_data.items():
            setattr(user, field, value)

        user = await self.repository.update(user)

        return self._to_response(user)

    async def update_password(
        self,
        user_id: int,
        data: UserPasswordUpdate,
    ) -> None:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserByIdNotFoundError(user_id)

        if not verify_password(
            data.old_password.get_secret_value(), user.password
        ):
            raise InvalidCurrentPasswordError

        user.password = hash_password(data.new_password.get_secret_value())

        await self.repository.update_password(user)

    async def delete(self, user_id: int) -> None:
        user = await self.repository.get_by_id(user_id)

        if user is None:
            raise UserByIdNotFoundError(user_id)

        if user.role.name == RoleType.ADMIN:
            raise CannotDeleteAdminError

        await self.repository.delete(user)

    async def get_auth_data_by_email(self, email: str) -> UserAuth:
        data = await self.repository.get_auth_data_by_email(email)

        if data is None:
            raise UserByEmailNotFoundError

        user_id, user_name, user_email, user_password = data

        return UserAuth(
            id=user_id,
            username=user_name,
            email=user_email,
            password_hash=user_password,
        )

    async def update_password_hash(self, user_id: int, new_hash: str) -> None:
        await self.repository.update_password_hash(user_id, new_hash)

    async def set_default_admin(self, data: UserCreate) -> None:
        admin_role_id = await self.repository.get_role_id_by_name(
            RoleType.ADMIN
        )

        if admin_role_id is None:
            raise AdminRoleNotFoundError

        existing_user = await self.repository.get_by_email(data.email)

        if existing_user is not None:
            if existing_user.role_id != admin_role_id:
                raise UserAlreadyExistsError
            return

        await self.repository.set_default_admin(
            name=data.name,
            email=data.email,
            password=hash_password(data.password.get_secret_value()),
            role_id=admin_role_id,
        )
