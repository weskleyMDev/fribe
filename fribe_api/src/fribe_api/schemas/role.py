from pydantic import BaseModel, ConfigDict

from fribe_api.models.role import RoleType


class RoleBase(BaseModel):
    name: RoleType
    description: str | None

class RoleCreate(RoleBase):
    pass

class RoleResponse(RoleBase):
    id: int

    model_config = ConfigDict(from_attributes=True)