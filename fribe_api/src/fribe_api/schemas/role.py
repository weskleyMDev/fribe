from pydantic import BaseModel, ConfigDict, Field

from fribe_api.models.role import RoleType


class RoleBase(BaseModel):
    name: RoleType
    description: str | None = Field(default=None, max_length=255)

    model_config = ConfigDict(str_strip_whitespace=True)


class RoleCreate(RoleBase):
    pass


class RoleResponse(RoleBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
