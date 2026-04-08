from pydantic import BaseModel, Field, ConfigDict
from datetime import date

class TravelProjectBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    name: str = Field(..., max_length=255)
    description: str | None = Field(None, max_length=255)
    start_date: date | None = None
    
class TravelProjectIn(TravelProjectBase):
    pass

class TravelProjectOut(TravelProjectBase):
    id: int