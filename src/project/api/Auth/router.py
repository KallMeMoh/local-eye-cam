from typing import Annotated
from fastapi import APIRouter , Depends , status
from .schemas import AuthResponse , RegistrationRequest , LoginRequest
from .service import AuthService
from .dependencies import get_auth_service


router= APIRouter(prefix="/api/auth" , tags=["auth"])

authservice = Annotated[AuthService , Depends(get_auth_service)]

@router.post(
    "/register" , 
  response_model= AuthResponse ,
   status_code=status.HTTP_201_CREATED) 
def register(userdata : RegistrationRequest , service: authservice):
  return service.register(userdata)

@router.post(
    "/login" , 
    response_model= AuthResponse,
    status_code=status.HTTP_200_OK)
def login(userdata: LoginRequest , service:authservice):
  return service.login(userdata)
