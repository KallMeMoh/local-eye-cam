from fastapi import Depends 
from project.api.exceptions import UnauthorizedError
from fastapi.security import HTTPAuthorizationCredentials , HTTPBearer
from project.api.logs.dependencies import get_auditlog_service
from project.api.logs.service import AuditLogService
import jwt
from typing import Callable
from sqlalchemy.orm import Session
from project.storage.database import get_session 
from .repository import IAuthRepository
from .service import AuthService
from .security import decode_token
from project.storage.database import get_session 

bearer_scheme = HTTPBearer(auto_error=False)

def get_auth_repository(session: Session = Depends(get_session))->IAuthRepository:
  #return AuthRepository(session)
  pass

def get_secret_verifier()-> Callable[[str],bool]:
  # qr_verify_method
  pass


def get_auth_service(
  repo : IAuthRepository= Depends(get_auth_repository),
  verifier : Callable[[str],bool] = Depends(get_secret_verifier),
  log : AuditLogService = Depends(get_auditlog_service)
)-> AuthService:
  return AuthService(repo , verifier, log)



def get_current_user(
  credentials : HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
  repo: IAuthRepository = Depends(get_auth_repository)
):
  if credentials is None:
    raise UnauthorizedError("Not authenticated")
  try:
    payload = decode_token(credentials.credentials)
  except jwt.PyJWTError:
    raise UnauthorizedError("Invalid or expired token")

  user = repo.get_user_by_username(payload["sub"])
  if user is None:
    raise UnauthorizedError("User not found")
  
  return user
