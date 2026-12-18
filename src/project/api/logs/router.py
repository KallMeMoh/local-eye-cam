from typing import Annotated
from fastapi import APIRouter , Depends , Query , status
from project.api.auth.dependencies import require_permission
from project.api.permissions import Permission
from .dependencies import get_auditlog_service
from .schemas import LogResponse
from .service import AuditLogService

router = APIRouter(
  prefix="/logs",
  tags=["audit logs"],
  dependencies=[Depends(require_permission(Permission.VIEW_AUDIT_LOGS))],
)
logsService = Annotated[AuditLogService , Depends(get_auditlog_service)]


@router.get( "",response_model= list[LogResponse],status_code=status.HTTP_200_OK)
def get_all_logs(
  service: logsService,
   limit: int = Query(10 , ge=1 , le=20) ,
   offset: int =  Query(0 , ge=0)
 ):
  return service.get_all_logs(limit , offset)


@router.get("/user/{username}",
  response_model= list[LogResponse],
  status_code=status.HTTP_200_OK)
def get_user_logs(
  username: str,
  service: logsService,
  limit: int = Query(10 , ge=1 , le=20) ,
  offset: int =  Query(0 , ge=0)
):
  return service.get_user_logs(username , limit , offset)


@router.get("/{log_id}",
  response_model= LogResponse,
  status_code=status.HTTP_200_OK)
def get_log_by_id(log_id: int , service: logsService):
  return service.get_log_by_id(log_id)
