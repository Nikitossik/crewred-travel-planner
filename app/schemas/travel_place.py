from pydantic import BaseModel, Field, ConfigDict
from datetime import date

class TravelPlaceBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    notes: str | None = Field(None, max_length=255)
    visited: bool = Field(..., description="Indicates whether the place has been visited or not")
    
class TravelPlaceIn(TravelPlaceBase):
    external_id: int = Field(..., description="ID of the place from external API")

class TravelPlaceUpdate(TravelPlaceBase):
    pass

class TravelPlaceOut(TravelPlaceBase):
    id: int
    external_id: int = Field(..., description="ID of the place from external API")
    travel_project_id: int = Field(..., description="ID of the associated travel project")

class TravelPlaceSimpleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    external_id: int = Field(..., description="ID of the place from external API")
    notes: str | None = Field(None, max_length=255)
    visited: bool = Field(..., description="Indicates whether the place has been visited or not")