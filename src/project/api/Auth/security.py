import os
from .schemas import TokenResponse
from datetime import UTC, datetime, timedelta
import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash


SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE = timedelta(minutes=30)
REFRESH_TOKEN_EXPIRE = timedelta(days=7)

password_hash = PasswordHash.recommended()

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)

def create_token(username : str , token_type: str , expires_delta : timedelta)-> str:
    now = datetime.now(UTC)
    payload= {
        "sub" : username,
        "type" : token_type,
        "iat": now,
        "exp": now + expires_delta
    }
    return jwt.encode(payload, SECRET_KEY , algorithm= ALGORITHM)

def create_access_token(username: str) -> str:
    return create_token(
        username, "access", ACCESS_TOKEN_EXPIRE 
    )


def create_refresh_token(username: str) -> str:
    return create_token(
        username, "refresh", REFRESH_TOKEN_EXPIRE 
    )


def create_token_pair(username: str)-> TokenResponse:
   return TokenResponse (
       access_token = create_access_token(username),
        refresh_token = create_refresh_token(username),
        expires_in = int(ACCESS_TOKEN_EXPIRE.total_seconds())
   )
 
      
  


def decode_token(token: str, expected_type: str = "access") -> dict:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    if payload.get("type") != expected_type:
        raise InvalidTokenError("Wrong token type")
    if not payload.get("sub"):
        raise InvalidTokenError("Missing subject")

    return payload









