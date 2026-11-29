from datetime import UTC, datetime

from .repository import IAuditLogRepository


class AuditLogService:
    def __init__(self, repo: IAuditLogRepository):
        self.repo = repo

    def log(self, author: str, description: str) -> None:
        self.repo.add_log(author, description, datetime.now(UTC))