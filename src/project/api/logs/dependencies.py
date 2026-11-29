from fastapi import Depends
from sqlalchemy.orm import Session

from project.storage.database import get_session

from .repository import IAuditLogRepository
from .service import AuditLogService


def get_auditlog_repository(
    session: Session = Depends(get_session),
) -> IAuditLogRepository:
    raise NotImplementedError   


def get_auditlog_service(
    repo: IAuditLogRepository = Depends(get_auditlog_repository),
) -> AuditLogService:
    return AuditLogService(repo)