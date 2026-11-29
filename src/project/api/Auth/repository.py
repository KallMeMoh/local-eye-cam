from abc import ABC, abstractmethod
from __future__ import annotations
from typing import TYPE_CHECKING

# temporary
if TYPE_CHECKING:
    from project.storage import User

class IAuthRepository(ABC):
    @abstractmethod
    def is_has_owner (self)-> bool:...
    
     
    @abstractmethod
    def get_user_by_username(self , username : str)-> User | None: ...


    @abstractmethod
    def add_owner(self , 
                  username: str , 
                  hashed_password: str , 
                  first_name : str , 
                  last_name : str
                  )-> User : ...
    #    add owner as a first user in users table & add owner_username in camera table




    


        

