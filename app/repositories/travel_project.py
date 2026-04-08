from .base import BaseRepository
from ..models.travel_project import TravelProject

class TravelProjectRepository(BaseRepository):
    model = TravelProject