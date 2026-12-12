from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

# temporary
if TYPE_CHECKING:
  from project.storage import User
  
class IUsersRepository(ABC):
    @abstractmethod
    def update_permissions(self , username: str , perm : int)-> User :...

    @abstractmethod
    def delete_user(self , username: str)->None:...

    @abstractmethod
    def get_all_users(self)-> list[User]:...



    