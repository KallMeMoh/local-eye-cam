from fastapi import Depends
from sqlalchemy.orm import Session

from project.api.auth.dependencies import get_auth_repository
from project.api.auth.repository import IAuthRepository
from project.api.logs.dependencies import get_auditlog_service
from project.api.logs.service import AuditLogService
from project.storage.database import get_session

from .repository import IUsersRepository
from .service import UsersService


def get_users_repository(session: Session = Depends(get_session)) -> IUsersRepository:
  # return UsersRepository(session)
  pass


def get_users_service(
  repo: IUsersRepository = Depends(get_users_repository),
  auth_repo: IAuthRepository = Depends(get_auth_repository),
  log: AuditLogService = Depends(get_auditlog_service),
) -> UsersService:
  return UsersService(repo, auth_repo, log)
