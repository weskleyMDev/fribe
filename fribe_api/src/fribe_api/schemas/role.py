from pydantic import BaseModel, ConfigDict, Field

from fribe_api.models.role import RoleType


class RoleBase(BaseModel):
    name: RoleType = Field(min_length=3, max_length=30)
    description: str | None = Field(default=None, max_length=255)


class RoleCreate(RoleBase):
    pass


class RoleResponse(RoleBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
