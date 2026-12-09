import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.core.secutiry import hash_password, verify_password
from fribe_api.models.role import Role, RoleType
from fribe_api.models.user import User
from fribe_api.schemas.user import UserCreate
from fribe_api.services.user import UserAlreadyExistsError, UserService


@pytest.mark.asyncio
async def test_set_default_admin_creates_user(
    test_session: AsyncSession,
):
    service = UserService(test_session)

    data = UserCreate(
        name="System Administrator",
        email="admin@test.com",
        password="admin123456",
    )

    # Cria o role necessário
    role = Role(
        name=RoleType.ADMIN,
        description="System Administrator",
    )

    test_session.add(role)
    await test_session.flush()

    await service.set_default_admin(data)

    result = await test_session.execute(
        select(User).where(User.email == data.email)
    )

    user = result.scalar_one_or_none()

    assert user is not None
    assert user.name == data.name
    assert user.email == data.email
    assert user.role_id == role.id
    assert user.password != data.password
    assert verify_password(data.password, user.password)


@pytest.mark.asyncio
async def test_set_default_admin_does_not_duplicate_user(
    test_session: AsyncSession,
):
    service = UserService(test_session)

    data = UserCreate(
        name="System Administrator",
        email="admin@test.com",
        password="admin123456",
    )

    role = Role(
        name=RoleType.ADMIN,
        description="System Administrator",
    )

    test_session.add(role)
    await test_session.flush()

    # Executa várias vezes
    await service.set_default_admin(data)
    await service.set_default_admin(data)
    await service.set_default_admin(data)

    result = await test_session.execute(
        select(func.count(User.id)).where(User.email == data.email)
    )

    count = result.scalar_one()

    assert count == 1


@pytest.mark.asyncio
async def test_set_default_admin_raises_when_email_belongs_to_another_user(
    test_session: AsyncSession,
):
    service = UserService(test_session)

    role = Role(
        name=RoleType.USER,
        description="Regular User",
    )

    admin_role = Role(
        name=RoleType.ADMIN,
        description="System Administrator",
    )

    test_session.add_all([role, admin_role])
    await test_session.flush()

    user = User(
        name="Regular User",
        email="admin@test.com",
        password=hash_password("password123"),
        role_id=role.id,
    )

    test_session.add(user)
    await test_session.flush()

    data = UserCreate(
        name="System Administrator",
        email="admin@test.com",
        password="admin123456",
    )

    with pytest.raises(UserAlreadyExistsError):
        await service.set_default_admin(data)

    assert user.role_id == role.id
