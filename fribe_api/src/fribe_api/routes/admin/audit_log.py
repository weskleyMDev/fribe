from fastapi import APIRouter, Depends, Query

from fribe_api.api.dependencies import AuditLogServiceDep
from fribe_api.core.dependencies import require_role
from fribe_api.enums.role import RoleType
from fribe_api.schemas.audit_log import AuditLogResponse

router = APIRouter(
    prefix="/admin/audit-logs",
    tags=["Admin - Audit Logs"],
    dependencies=[Depends(require_role(RoleType.ADMIN))],
)


@router.get("/", response_model=list[AuditLogResponse])
async def get_all_logs(
    service: AuditLogServiceDep, skip: int = Query(0, ge=0)
) -> list[AuditLogResponse]:
    return await service.get_all(skip)
