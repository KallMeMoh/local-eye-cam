from project.api.exceptions import NotFoundError , ForbiddenError
from project.api.logs.service import AuditLogService
from project.api.permissions import permissions_from_names
from project.api.auth.repository import IAuthRepository
from .repository import IUsersRepository

class UsersService:
  def __init__(
    self,
    repo: IUsersRepository,
    auth_repo: IAuthRepository,
    audit: AuditLogService
  ):
    self.repo = repo
    self.auth_repo = auth_repo
    self.audit = audit




  def get_all_users(self):
    return self.repo.get_all_users()


  def add_permissions(
    self,
    owner: str,
    username: str,
    names: list[str]
    ):
     user = self._get_target_user(owner , username , "add permissions to")
     new_value = user.permissions | permissions_from_names(names)
     updated = self.repo.update_permissions(username , new_value)
     self.audit.add_log(owner , f"Added permissions to {username}: {', '.join(names)}")
     return updated


  def remove_permissions(
    self,
    owner: str,
    username: str,
    names: list[str]
  ):
    user = self._get_target_user(owner , username , "remove permissions from")
    new_value = user.permissions & ~permissions_from_names(names)
    updated = self.repo.update_permissions(username , new_value)
    self.audit.log(owner , f"Removed permissions from {username}: {', '.join(names)}")
    return updated



  def delete_user_account(self , owner: str , username: str)-> None:
    self._get_target_user(owner , username , "delete")
    self.repo.delete_user(username)
    self.audit.log(owner , f"Deleted user {username}")




  def force_logout(self , owner: str , username: str)-> None:
   self._get_target_user(owner , username , "log out")
   self.auth_repo.set_token_hash(username , None)
   self.audit.log(owner , f"Forced logout of {username}")



  def _get_target_user(self , owner: str , username: str , action: str):
     user = self.auth_repo.get_user_by_username(username)
     if user is None:
      raise NotFoundError("User not found")

     if username == owner:
      raise ForbiddenError(f"You can't {action} the owner account")
     return user


  