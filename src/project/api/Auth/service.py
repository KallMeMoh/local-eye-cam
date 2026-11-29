from fastapi import HTTPException , status
from project.api.logs.service import AuditLogService
from typing import Callable
from .schemas import RegistrationRequest, AuthResponse , Loginrequest , UserResponse
from .security import PasswordHash , get_password_hash , verify_password , create_token_pair
from .repository import IAuthRepository

class AuthService:
    def __init__(self , repo : IAuthRepository , 
                 verify_secret : Callable[[str], bool] ,
                 audit : AuditLogService):
        self.repo= repo
        self.verify_secret = verify_secret
        self.audit = audit
        


    def register_owner( self ,data: RegistrationRequest)-> AuthResponse:
        if self.repo.is_has_owner():
            raise HTTPException(status.HTTP_403_FORBIDDEN , "Setup has already been completed")
        if not self.verify_secret(data.secret):
             raise HTTPException(status.HTTP_403_FORBIDDEN , " Invalid or expired setup secret")
        user = self.repo.add_owner(
            username= data.username,
            hashed_password= get_password_hash(data.password),
            first_name= data.first_name,
            last_name= data.last_name
        )
        self.audit.log(user.username, "Owner account created")
        tokens = create_token_pair(user.username)
        return AuthResponse(user=UserResponse.model_validate(user), **tokens.model_dump())

    def login(self, login : Loginrequest)-> AuthResponse:
        user= self.repo.get_user_by_username(login.username)
        if user is None or not verify_password(login.password , user.password):
          raise HTTPException(status.HTTP_401_UNAUTHORIZED , "Invalid username or password")
        self.audit.log(user.username, "Logged in")
        tokens = create_token_pair(user.username)
        return AuthResponse(user=UserResponse.model_validate(user) , **tokens.model_dump())