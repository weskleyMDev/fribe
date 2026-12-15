from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from fribe_api.v1.core.constants import MAX_INT


class AccessTokenPayload(BaseModel):
    model_config = ConfigDict(extra="ignore")

    sub: int = Field(gt=0, le=MAX_INT)
    jti: UUID
