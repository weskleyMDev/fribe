from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from fribe_api.v1.enums.audit_log import AuditAction, AuditEntity


class AuditLogCreate(BaseModel):
    entity_type: AuditEntity
    entity_id: int = Field(gt=0)
    action: AuditAction
    changes: dict[str, Any] | None = None


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entity_type: AuditEntity
    entity_id: int
    action: AuditAction
    changes: dict[str, Any] | None
    created_at: datetime
    user_id: int | None
