from fastapi import APIRouter , Depends , status
from .schemas import AuthResponse , RegistrationRequest , Loginrequest
from .service import AuthService
from .dependencies import get_auth_service
from typing import Annotated

router= APIRouter(prefix="/api/auth" , tags=["auth"])

authservice = Annotated[AuthService , Depends(get_auth_service)]



@router.post("/owner" , response_model= AuthResponse , status_code=status.HTTP_201_CREATED)
def register_owner(userdata : RegistrationRequest , service: authservice):
    return service.register_owner(userdata)

@router.post("/login" , response_model= AuthResponse)
def login(userdata: Loginrequest , service:authservice):
    return service.login(userdata)




