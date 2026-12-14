from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any, cast
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.models.audit_log import AuditLog
from fribe_api.v1.repositories.audit_log import AuditLogRepository
from fribe_api.v1.schemas.audit_log import AuditLogCreate, AuditLogResponse


def serialize_changes(value: Any) -> Any:
    """Convert values into JSON-compatible types."""

    if isinstance(value, Enum):
        return value.value

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, UUID):
        return str(value)

    if isinstance(value, dict):
        typed_value = cast(dict[Any, Any], value)
        return {
            str(key): serialize_changes(item)
            for key, item in typed_value.items()
        }

    if isinstance(value, (list, tuple)):
        typed_value = cast(list[Any] | tuple[Any, ...], value)
        return [serialize_changes(item) for item in typed_value]

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    raise TypeError(f"Unsupported audit value type: {type(value).__name__}")


class AuditLogService:
    def __init__(self, session: AsyncSession):
        self.repository = AuditLogRepository(session)

    @staticmethod
    def _to_response(audit_log: AuditLog) -> AuditLogResponse:
        return AuditLogResponse.model_validate(audit_log)

    async def create_log(
        self,
        data: AuditLogCreate,
        user_id: int | None,
    ) -> AuditLogResponse:

        audit_log = AuditLog(
            entity_type=data.entity_type.value,
            entity_id=data.entity_id,
            action=data.action.value,
            changes=serialize_changes(data.changes),
            user_id=user_id,
        )

        audit_log = await self.repository.create(audit_log)
        return self._to_response(audit_log)

    async def get_all(self, skip: int) -> list[AuditLogResponse]:
        audit_logs = await self.repository.get_all(skip)
        return [self._to_response(audit_log) for audit_log in audit_logs]

    async def get_by_user_id(
        self, user_id: int, skip: int
    ) -> list[AuditLogResponse]:
        audit_logs = await self.repository.get_by_user_id(user_id, skip)

        return [self._to_response(audit_log) for audit_log in audit_logs]

    async def get_by_entity(
        self, entity_id: int, skip: int
    ) -> list[AuditLogResponse]:
        audit_logs = await self.repository.get_by_entity(entity_id, skip)

        return [self._to_response(audit_log) for audit_log in audit_logs]
