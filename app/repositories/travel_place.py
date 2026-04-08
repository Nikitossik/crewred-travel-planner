from .base import BaseRepository
from ..models.travel_place import TravelPlace

class TravelPlaceRepository(BaseRepository):
    model = TravelPlace
    
    def get_by_project_id(self, project_id: int):
        return self.query().filter(self.model.travel_project_id == project_id).all()
    
    def get_by_external_id_and_project(self, external_id: int, project_id: int):
        return self.query().filter(
            self.model.external_id == external_id,
            self.model.travel_project_id == project_id
        ).first()