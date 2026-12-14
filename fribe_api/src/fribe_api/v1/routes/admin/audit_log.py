from fastapi import APIRouter, Query

from fribe_api.v1.api.dependencies import AuditLogServiceDep
from fribe_api.v1.schemas.audit_log import AuditLogResponse

router = APIRouter()


@router.get("/", response_model=list[AuditLogResponse])
async def get_all_logs(
    service: AuditLogServiceDep, skip: int = Query(0, ge=0)
) -> list[AuditLogResponse]:
    return await service.get_all(skip)
