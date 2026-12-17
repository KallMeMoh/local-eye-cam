from typing import Annotated

from fastapi import APIRouter, Depends, status

from .dependencies import get_auth_service
from .schemas import AuthResponse, Loginrequest, RegistrationRequest
from .service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])

authservice = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/owner", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_owner(userdata: RegistrationRequest, service: authservice):
  return service.register_owner(userdata)


@router.post("/login", response_model=AuthResponse)
def login(userdata: Loginrequest, service: authservice):
  return service.login(userdata)
