from typing import Annotated
from fastapi import APIRouter , Depends , status
from .schemas import AuthResponse , RegistrationRequest , LoginRequest , UserResponse
from .service import AuthService
from .dependencies import get_auth_service ,get_current_user


router= APIRouter(prefix="/auth" , tags=["auth"])

authService = Annotated[AuthService , Depends(get_auth_service)]

@router.post(
    "/register" , 
  response_model= AuthResponse ,
   status_code=status.HTTP_201_CREATED) 
def register(userdata : RegistrationRequest , service: authService):
  return service.register(userdata)

@router.post(
    "/login" , 
    response_model= AuthResponse,
    status_code=status.HTTP_200_OK)
def login(userdata: LoginRequest , service:authService):
  return service.login(userdata)

@router.get(
  "/me",
  response_model= UserResponse,
  status_code=status.HTTP_200_OK)
def me(user = Depends(get_current_user)):
  return user


@router.post(
  "/logout",
  status_code=status.HTTP_204_NO_CONTENT)
def logout(service: authService , user = Depends(get_current_user)):
  service.logout(user.username)


