from enum import IntFlag 

class Permission(IntFlag):
    NONE= 0
    VIEW_LIVE_STREAM = 1    #00000001  default permission 
    MOVE_CAMERA = 2
    VIEW_SAVED_CLIPS = 4
    MANAGE_CLIPS = 8
    MANAGE_USERS = 16
    MANAGE_ALERTS = 32
    VIEW_AUDIT_LOGS = 64


owner_permissions = (
     Permission.VIEW_LIVE_STREAM |
     Permission.MOVE_CAMERA |
     Permission.VIEW_SAVED_CLIPS |
     Permission.MANAGE_CLIPS |
     Permission.MANAGE_USERS |
     Permission.MANAGE_ALERTS |
     Permission.VIEW_AUDIT_LOGS
)

Default_user_permission = Permission.VIEW_LIVE_STREAM


def has_permission(value: int , required: Permission)-> bool:
 return (value & required) == required


#permissions for specific user
def permission_names(value: int) -> list[str]:
  result = []
  for p in Permission:                      
    if p.value and has_permission(value, p):
      result.append(p.name)      
  return result


def all_permission_names()-> list[str]:
  result = []
  for p in Permission:
    if p.value:
      result.append(p.name)
  return result


def permissions_from_names(names: list[str])-> int:
  value = Permission.NONE
  for name in names:
    value |= Permission[name]
  return int(value)

