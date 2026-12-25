import hmac
from typing import Callable

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi import WebSocket , WebSocketException , status
from project.api.permissions import Permission, has_permission
from sqlalchemy.orm import Session

from project.api.exceptions import ForbiddenError, UnauthorizedError
from project.api.logs.dependencies import get_auditlog_service
from project.api.logs.service import AuditLogService
from project.storage.database import get_session

from .repository import IAuthRepository
from .security import decode_token, hash_token
from .service import AuthService

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_repository(session: Session = Depends(get_session)) -> IAuthRepository:
  # return AuthRepository(session)
  pass


def get_secret_verifier() -> Callable[[str], bool]:
  # qr_verify_method
  pass


def get_auth_service(
  repo: IAuthRepository = Depends(get_auth_repository),
  verifier: Callable[[str], bool] = Depends(get_secret_verifier),
  log: AuditLogService = Depends(get_auditlog_service),
) -> AuthService:
  return AuthService(repo, verifier, log)


def get_current_user(
  credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
  repo: IAuthRepository = Depends(get_auth_repository),
):
  if credentials is None:
    raise UnauthorizedError("Not authenticated")

  token = credentials.credentials
  try:
    payload = decode_token(token)
  except jwt.PyJWTError:
    raise UnauthorizedError("Invalid or expired token")

  user = repo.get_user_by_username(payload["sub"])
  if user is None:
    raise UnauthorizedError("User not found")

  if user.token_hash is None or not hmac.compare_digest(
    user.token_hash, hash_token(token)
  ):
    raise UnauthorizedError("Session ended, please log in again")

  return user


def require_permission(required: Permission):
  def checker(user=Depends(get_current_user)):
    if not has_permission(user.permissions, required):
      raise ForbiddenError("You don't have permission to do this")
    return user

  return checker


def require_owner(
  user=Depends(get_current_user), repo: IAuthRepository = Depends(get_auth_repository)
):
  if not repo.is_owner(user.username):
    raise ForbiddenError("Only owner can do this")
  return user


def get_current_user_ws(
    ws: WebSocket ,
    repo : IAuthRepository = Depends(get_auth_repository)
):
  authorization = ws.headers.get("Authorization")
  if authorization is None:
    raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)       
  scheme, _, token = authorization.partition(" ")
  if scheme.lower() != "bearer" or not token:
    raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
  credentials = HTTPAuthorizationCredentials(
  scheme= scheme,
  credentials= token
  )
  try:
    return get_current_user(credentials=credentials , repo= repo)
  except UnauthorizedError:
    raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
