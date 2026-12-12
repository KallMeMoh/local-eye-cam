from datetime import UTC, datetime
from project.api.exceptions import NotFoundError

from .repository import IAuditLogRepository

class AuditLogService:
  def __init__(self, repo: IAuditLogRepository):
    self.repo = repo

  def add_log(self, author: str, description: str) -> None:
    self.repo.add_log(author, description, datetime.now(UTC))

  def get_log_by_id(self, log_id: int):
    log = self.repo.get_log_by_id(log_id)
    if log is None:
      raise NotFoundError("Log not found")
    return log


  def get_all_logs(self, limit: int, offset: int):
    return self.repo.get_all_logs(limit, offset)
  

  def get_user_logs(self, username: str, limit: int, offset: int):
    return self.repo.get_user_logs(username, limit, offset)