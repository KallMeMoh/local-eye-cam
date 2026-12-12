from pydantic import BaseModel , Field ,ConfigDict , AfterValidator , field_validator
from typing import Annotated
from project.api.permissions import permission_names

def validate_password_strength(value: str) -> str:
  if any(c.isspace() for c in value):
    raise ValueError("Password must not contain spaces")
  if not any(c.isalpha() for c in value):
    raise ValueError("Password must contain at least one letter")
  if not any(not c.isalnum() for c in value):
    raise ValueError("Password must contain at least one symbol")
  return value

Password_validation = Annotated[
  str, 
  Field(min_length=8 , max_length=40 ) ,
  AfterValidator(validate_password_strength)
]

class RegistrationRequest(BaseModel):
  secret: str
  username: str = Field(min_length=3, max_length=20)
  password: Password_validation
  first_name: str = Field(min_length=2,max_length=20)
  last_name: str = Field(min_length=2,max_length=20)



class UserResponse(BaseModel):
  model_config = ConfigDict(from_attributes= True)
  username: str
  first_name: str
  last_name: str
  permissions : list[str]


  @field_validator("permissions" , mode= "before")
  @classmethod
  def permissions_to_names(cls , value):
    if isinstance(value , int):
      return permission_names(value)
    return value
  


class LoginRequest(BaseModel):
  username: str
  password :str

class TokenResponse(BaseModel):
  access_token: str
  token_type: str = "bearer"
  expires_in: int    

class AuthResponse(TokenResponse):
  user: UserResponse




