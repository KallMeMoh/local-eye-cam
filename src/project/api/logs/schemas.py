from datetime import datetime
from pydantic import BaseModel , ConfigDict



class LogResponse(BaseModel):
  model_config = ConfigDict(from_attributes= True)
  id: int
  author: str
  description: str
  date_time: datetime