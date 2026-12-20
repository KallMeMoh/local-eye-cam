from project.api.permissions import all_permission_names
from pydantic import BaseModel, field_validator


class PermissionsRequest(BaseModel):
  permissions: list[str]

  @field_validator("permissions")
  @classmethod
  def check_names(cls, names):
    valid = all_permission_names()
    unknown = [n for n in names if n not in valid]
    if unknown:
      raise ValueError(f"Unknown permissions: {', '.join(unknown)}")
    return names
