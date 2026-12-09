import pytest
from sqlalchemy import select

from fribe_api.models.role import Role, RoleType
from fribe_api.services.role import RoleService

MIN_LEN = 2


@pytest.mark.asyncio
async def test_set_standards_roles_creates_roles(test_session):
    service = RoleService(test_session)

    await service.set_standards_roles()

    result = await test_session.execute(select(Role))
    roles = result.scalars().all()

    assert len(roles) == MIN_LEN

    role_names = {role.name for role in roles}

    assert role_names == {
        RoleType.ADMIN,
        RoleType.USER,
    }


@pytest.mark.asyncio
async def test_set_standards_roles_does_not_create_duplicates(
    test_session,
):
    service = RoleService(test_session)

    # Primeira execução
    await service.set_standards_roles()

    # Segunda execução
    await service.set_standards_roles()

    result = await test_session.execute(select(Role))
    roles = result.scalars().all()

    assert len(roles) == MIN_LEN

    role_names = {role.name for role in roles}

    assert role_names == {
        RoleType.ADMIN,
        RoleType.USER,
    }
