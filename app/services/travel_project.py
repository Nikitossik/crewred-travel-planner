from sqlalchemy.orm import Session
from ..repositories.travel_project import TravelProjectRepository
from ..models.travel_project import TravelProject
from ..schemas.travel_project import TravelProjectIn
from .base import BaseService


class TravelProjectService(BaseService[TravelProject, TravelProjectIn]):
    def __init__(self, db: Session):
        self.repo = TravelProjectRepository(db)
        super().__init__(db, TravelProject, TravelProjectRepository(db))