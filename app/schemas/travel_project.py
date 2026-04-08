from pydantic import BaseModel, Field, ConfigDict
from datetime import date
from typing import Union, Generic, TypeVar

from .travel_place import TravelPlaceSimpleOut

T = TypeVar('T')

class TravelProjectBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    name: str = Field(..., max_length=255)
    description: str | None = Field(None, max_length=255)
    start_date: date | None = None
    completed: bool = Field(False, description="Whether all places in the project have been visited")
    
class TravelProjectIn(TravelProjectBase):
    place_ids: list[int] | None = Field(None, description="List of travel place IDs associated with the project from external API")

class TravelProjectUpdate(TravelProjectBase):
    pass

class TravelProjectOut(TravelProjectBase):
    id: int
    places: list[TravelPlaceSimpleOut] = Field([], description="List of places in the project")

class AddPlaceToProjectRequest(BaseModel):
    place_ids: list[int] = Field(..., description="Travel place IDs to add to the project")

class ResourceWithMessages(BaseModel, Generic[T]):
    resource: T
    messages: list[str] = []
    warnings: list[str] = []

TravelProjectResponse = Union[TravelProjectOut, ResourceWithMessages[TravelProjectOut]]