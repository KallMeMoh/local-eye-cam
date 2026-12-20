from typing import Annotated
from fastapi import APIRouter , Depends , status
from project.api.auth.dependencies import require_owner
from project.api.auth.schemas import UserResponse
from .dependencies import get_users_service
from .schemas import PermissionsRequest
from .service import UsersService

router = APIRouter(prefix="/users", tags=["users"] , dependencies= [Depends(require_owner)])

usersService = Annotated[UsersService , Depends(get_users_service)]


@router.get(
  "",
  response_model= list[UserResponse],
  status_code=status.HTTP_200_OK)
def get_all_users(service: usersService):
  return service.get_all_users()


@router.post(
  "/{username}/grant_permissions",
  response_model= UserResponse,
  status_code=status.HTTP_200_OK)
def grant_permissions(
  username: str,
  body: PermissionsRequest,
  service: usersService,
  owner = Depends(require_owner)
):
  return service.add_permissions(owner.username , username , body.permissions)


@router.post(
  "/{username}/revoke_permissions",
  response_model= UserResponse,
  status_code=status.HTTP_200_OK)
def revoke_permissions(
  username: str,
  body: PermissionsRequest,
  service: usersService,
  owner = Depends(require_owner)
):
  return service.remove_permissions(owner.username , username , body.permissions)


@router.delete(
  "/{username}",
  status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
  username: str,
  service: usersService,
  owner = Depends(require_owner)
):
  service.delete_user(owner.username , username)


@router.post(
  "/{username}/logout",
  status_code=status.HTTP_204_NO_CONTENT)
def force_logout(
  username: str,
  service: usersService,
  owner = Depends(require_owner)
):
  service.force_logout(owner.username , username)



