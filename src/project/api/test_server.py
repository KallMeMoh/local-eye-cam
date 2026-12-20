from datetime import datetime
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from project.api.auth.dependencies import get_auth_repository, get_secret_verifier
from project.api.auth.repository import IAuthRepository
from project.api.auth.router import router as auth_router
from project.api.exceptions import AppError
from project.api.logs.dependencies import get_auditlog_repository
from project.api.logs.repository import IAuditLogRepository
from project.api.logs.router import router as logs_router
from project.api.users.dependencies import get_users_repository
from project.api.users.repository import IUsersRepository
from project.api.users.router import router as users_router


class FakeStore(IAuthRepository, IUsersRepository, IAuditLogRepository):
  def __init__(self):
    self.users: dict[str, SimpleNamespace] = {}
    self.owner_username: str | None = None
    self.logs: list[SimpleNamespace] = []
    self._next_log_id = 1

  # auth methods
  def has_owner(self) -> bool:
    return self.owner_username is not None

  def is_owner(self, username: str) -> bool:
    return username == self.owner_username

  def get_user_by_username(self, username: str):
    return self.users.get(username)

  def _new_user(self, username, hashed_password, first_name, last_name, permissions):
    user = SimpleNamespace(
      username=username,
      hashed_password=hashed_password,
      first_name=first_name,
      last_name=last_name,
      permissions=permissions,
      token_hash=None,
    )
    self.users[username] = user
    return user

  def add_owner(self, username, hashed_password, first_name, last_name, permissions):
    self.owner_username = username
    return self._new_user(username, hashed_password, first_name, last_name, permissions)

  def add_user(self, username, hashed_password, first_name, last_name, permissions):
    return self._new_user(username, hashed_password, first_name, last_name, permissions)

  def set_token_hash(self, username: str, token_hash: str | None) -> None:
    if username in self.users:
      self.users[username].token_hash = token_hash

  # users methods

  def update_permissions(self, username: str, perm: int):
    user = self.users[username]
    user.permissions = perm
    return user

  def delete_user(self, username: str) -> None:
    self.users.pop(username, None)

  def get_all_users(self):
    return list(self.users.values())

  # logs methods
  def add_log(self, author: str, description: str, date_time: datetime) -> None:
    self.logs.append(
      SimpleNamespace(
        id=self._next_log_id,
        author=author,
        description=description,
        date_time=date_time,
      )
    )
    self._next_log_id += 1

  def get_log_by_id(self, id: int):
    return next((log for log in self.logs if log.id == id), None)

  def get_all_logs(self, limit: int, offset: int):
    newest_first = list(reversed(self.logs))
    return newest_first[offset : offset + limit]

  def get_user_logs(self, username: str, limit: int, offset: int):
    mine = [log for log in reversed(self.logs) if log.author == username]
    return mine[offset : offset + limit]


app = FastAPI()


@app.exception_handler(AppError)
def app_error_handler(request, exc: AppError):
  return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(logs_router)

store = FakeStore()
app.dependency_overrides[get_auth_repository] = lambda: store
app.dependency_overrides[get_users_repository] = lambda: store
app.dependency_overrides[get_auditlog_repository] = lambda: store
app.dependency_overrides[get_secret_verifier] = lambda: lambda s: s == "dev"
