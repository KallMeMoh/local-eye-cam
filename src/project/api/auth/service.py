from project.api.exceptions import ForbiddenError , ConflictError , UnauthorizedError
from project.api.logs.service import AuditLogService
from typing import Callable
from project.api.permissions import owner_permissions , Default_user_permission 
from .schemas import RegistrationRequest, AuthResponse , LoginRequest , UserResponse
from .security import (get_password_hash , verify_password , create_access_token ,
ACCESS_TOKEN_EXPIRE , hash_token)
from .repository import IAuthRepository

class AuthService:
  def __init__(
    self, 
    repo: IAuthRepository,
    verify_secret : Callable[[str], bool] ,
    audit : AuditLogService
  ):
    self.repo= repo
    self.verify_secret = verify_secret
    self.audit = audit

  def register_owner(
    self,
    data: RegistrationRequest
  )-> AuthResponse:
    if not self.verify_secret(data.secret):
      raise ForbiddenError("Invalid or expired setup secret")
    owner = self.repo.add_owner(
      username= data.username,
      hashed_password= get_password_hash(data.password),
      first_name= data.first_name,
      last_name= data.last_name ,
      permissions= int(owner_permissions)
    )
    return self._build_auth_response(
            owner,
            "Owner account created"
        )


       
       
 

  def register_user(
    self,
    data: RegistrationRequest
  )-> AuthResponse:
    if not self.verify_secret(data.secret):
      raise ForbiddenError("Invalid or expired secret")
    if self.repo.get_user_by_username(data.username) is not None :
      raise ConflictError("Username already taken , try anthor one")

    user = self.repo.add_user(
        username= data.username,
        hashed_password= get_password_hash(data.password),
        first_name= data.first_name,
        last_name= data.last_name ,
        permissions= int(Default_user_permission)
    )
    return self._build_auth_response(
      user , 
      "New user registration" 
    )
    
    

  def register(
      self, 
    data: RegistrationRequest
  )-> AuthResponse:
    if not self.repo.has_owner():
      return self.register_owner(data)
    
    return self.register_user(data)

    

  def login(self, login : LoginRequest)-> AuthResponse:
    user = self.repo.get_user_by_username(login.username)
    if user is None or not verify_password(login.password , user.password):
      raise UnauthorizedError("Invalid username or password")
    return self._build_auth_response(
      user ,
      "Logged in" 
    )


  def logout(self, username:str)-> None:
    self.repo.set_token_hash(username , None)
    self.audit.log(username , "Logged out")
  

  
  def _build_auth_response(
        self,
        user,
        event: str
    ) -> AuthResponse:
        token = create_access_token(user.username)
        self.repo.set_token_hash(user.username , hash_token(token))
        self.audit.add_log(user.username, event)
        return AuthResponse(
            access_token=token,
            token_type="bearer",
            expires_in=int(ACCESS_TOKEN_EXPIRE.total_seconds()),
            user=UserResponse.model_validate(user)
        )

       