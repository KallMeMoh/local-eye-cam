from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

# temporary
if TYPE_CHECKING:
  from project.storage import Logs

class IAuditLogRepository(ABC):
  @abstractmethod
  def add_log(self, author: str, description: str, date_time: datetime) -> None: ...

  @abstractmethod
  def get_log_by_id(self ,id : int) -> Logs|None :...

  @abstractmethod 
  def get_all_logs(self , limit : int , offset: int) -> list[Logs]:...

  @abstractmethod 
  def get_user_logs(self, username: str, limit : int , offset: int )-> list[Logs] : ... 
 