import os
from datetime import UTC, datetime, timedelta
import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash


SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE = timedelta(days=30)


password_hash = PasswordHash.recommended()

def verify_password(plain_password, hashed_password):
  return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
  return password_hash.hash(password)


def create_access_token(
    username: str , 
    permissions : int
  ) -> str:
    now = datetime + now(UTC)

    payload = {
      "sub": username,
      "permissions" : int(permissions),
      "iat": now,
      "exp": now + ACCESS_TOKEN_EXPIRE
    }     
    return jwt.encode(payload, SECRET_KEY , algorithm= ALGORITHM)



  
def decode_token(token: str) -> dict:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    if not payload.get("sub"):
        raise InvalidTokenError("Missing subject")
    
    permissions = payload.get("permissions")
    if not isinstance(permissions, int) or isinstance(permissions, bool):
        raise InvalidTokenError("Invalid permissions")

    return payload
















