from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.models.audit_log import AuditLog
from fribe_api.repositories.audit_log import AuditLogRepository
from fribe_api.schemas.audit_log import AuditLogCreate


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
        return {
            str(key): serialize_changes(item)  # type: ignore
            for key, item in value.items()  # type: ignore
        }

    if isinstance(value, (list, tuple)):
        return [serialize_changes(item) for item in value]  # type: ignore

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    raise TypeError(f"Unsupported audit value type: {type(value).__name__}")


class AuditLogService:
    def __init__(self, session: AsyncSession):
        self.repository = AuditLogRepository(session)

    async def create_log(
        self,
        data: AuditLogCreate,
        user_id: int | None,
    ) -> AuditLog:

        audit_log = AuditLog(
            entity_type=data.entity_type.value,
            entity_id=data.entity_id,
            action=data.action.value,
            changes=serialize_changes(data.changes),
            user_id=user_id,
        )

        return await self.repository.create(audit_log)

    async def get_all(self, skip: int) -> list[AuditLog]:
        return await self.repository.get_all(skip)

    async def get_by_user_id(self, user_id: int, skip: int) -> list[AuditLog]:
        return await self.repository.get_by_user_id(user_id, skip)

    async def get_by_entity(self, entity_id: int, skip: int) -> list[AuditLog]:
        return await self.repository.get_by_entity(entity_id, skip)
