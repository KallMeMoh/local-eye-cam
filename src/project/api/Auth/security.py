from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from fastapi import Depends




oauth2_schema = OAuth2PasswordBearer(tokenUrl= "")

#token = Annotated[str , Depends(oauth2_schema)]