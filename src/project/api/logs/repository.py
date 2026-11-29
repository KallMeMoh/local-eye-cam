from abc import ABC, abstractmethod
from datetime import datetime


class IAuditLogRepository(ABC):
    @abstractmethod
    def add_log(self, author: str, description: str, date_time: datetime) -> None: ...


    # @abstractmethod
    # def get_log_by_id(id : int) -> log

    # @abstractmethod 
    # def get_all_logs() -> list of logs

#    @abstractmethod 
#    def get_user_logs(username: str)-> logs of specific user 