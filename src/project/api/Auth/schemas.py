from pydantic import BaseModel , Field ,ConfigDict , AfterValidator
from typing import Annotated

def validate_password_strength(value: str) -> str:
    if any(c.isspace() for c in value):
        raise ValueError("Password must not contain spaces")
    if not any(c.isalpha() for c in value):
        raise ValueError("Password must contain at least one letter")
    if not any(not c.isalnum() for c in value):
        raise ValueError("Password must contain at least one symbol")
    return value



Password_validation = Annotated[str, Field(min_length=8 , max_length=40 ) , AfterValidator(validate_password_strength)]
           
         

class RegistrationRequest(BaseModel):
    secret: str
    username: str = Field(min_length=3, max_length=20)
    password: Password_validation
    first_name: str = Field(max_length=20)
    last_name: str = Field(max_length=20)



class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes= True)
    username: str
    first_name: str
    last_name: str


class Loginrequest(BaseModel):
      username: str
      password :str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int    

class AuthResponse(TokenResponse):
    user: UserResponse




