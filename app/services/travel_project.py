from sqlalchemy.orm import Session
import httpx
from fastapi import HTTPException, status
from ..repositories.travel_project import TravelProjectRepository
from ..repositories.travel_place import TravelPlaceRepository
from ..models.travel_project import TravelProject
from ..models.travel_place import TravelPlace
from ..schemas.travel_project import TravelProjectIn, ResourceWithMessages
from ..schemas.shared import BaseQueryParams, PaginatedResponse
from .base import BaseService
from typing import Optional
from ..config import setting


class TravelProjectService(BaseService[TravelProject, TravelProjectIn]):
    def __init__(self, db: Session):
        self.project_repo = TravelProjectRepository(db)
        self.place_repo = TravelPlaceRepository(db)
        super().__init__(db, TravelProject, TravelProjectRepository(db))
    
    def check_places_limit(self, project_id: int, additional_count: int = 1):
        current_count = len(self.place_repo.get_by_project_id(project_id))
        if current_count + additional_count > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot add {additional_count} place(s). Project has {current_count}/10 places"
            )
    
    def check_place_exists_in_project(self, project_id: int, external_id: int):
        current_places = self.place_repo.get_by_project_id(project_id)
        if external_id in {place.external_id for place in current_places}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Place {external_id} already exists in project"
            )
    
    async def validate_place_in_api(self, place_id: int):
        api_result = await self.check_places_with_api([place_id])
        if place_id not in api_result["existing"]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Place {place_id} not found in external API"
            )
    
    def update_project_completion_status(self, project_id: int):
        places = self.place_repo.get_by_project_id(project_id)
        if places and all(place.visited for place in places):
            project = self.get_by_id(project_id)
            if not project.completed:
                self.repo.update(project, {"completed": True})
    
    def verify_place_belongs_to_project(self, project_id: int, place_id: int):
        place = self.place_repo.get(place_id)
        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Place {place_id} not found"
            )
        if place.travel_project_id != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Place {place_id} does not belong to project {project_id}"
            )
        return place
    
    async def check_places_with_api(self, place_ids: list[int]):
        async with httpx.AsyncClient() as client:
            ids_str = ",".join(map(str, place_ids))
            response = await client.get(f"{setting.EXTERNAL_API_BASE_URL}/api/v1/places", params={"ids": ids_str})
            if response.status_code != 200:
                return {"existing": [], "missing": place_ids}
    
            api_data = response.json()
            existing_places = api_data.get("data", [])
            existing_ids = [place["id"] for place in existing_places]
            missing_ids = [place_id for place_id in place_ids if place_id not in existing_ids]
            
            return {
                "existing": existing_ids,
                "missing": missing_ids       
            }
    
    async def create_with_places(self, travel_project: TravelProjectIn, place_ids: Optional[list[int]] = None):
        project = self.create(travel_project)
        
        if not place_ids:
            return project
        
        messages, warnings = [], []
        current_places = self.place_repo.get_by_project_id(project.id)
        current_external_ids = {place.external_id for place in current_places}
        
        api_result = await self.check_places_with_api(place_ids)
        existing_ids = api_result["existing"]
        missing_ids = api_result["missing"]
        
        new_place_ids = [pid for pid in existing_ids if pid not in current_external_ids]
        already_exists_ids = [pid for pid in existing_ids if pid in current_external_ids]
        
        max_new_places = 10 - len(current_places)
        if len(new_place_ids) > max_new_places:
            places_to_add = new_place_ids[:max_new_places]
            limit_exceeded_ids = new_place_ids[max_new_places:]
        else:
            places_to_add = new_place_ids
            limit_exceeded_ids = []
        
        for external_id in places_to_add:
            self.place_repo.create({
                "external_id": external_id,
                "travel_project_id": project.id,
                "notes": None,
                "visited": False
            })
        
        if missing_ids:
            warnings.append(f"Skipped {len(missing_ids)} places (not found in API)")
        if already_exists_ids:
            warnings.append(f"Skipped {len(already_exists_ids)} places (already in project)")
        if limit_exceeded_ids:
            warnings.append(f"Skipped {len(limit_exceeded_ids)} places (exceeds limit of 10)")
        
        if messages or warnings:
            return ResourceWithMessages(resource=project, messages=messages, warnings=warnings)
        return project
    
    def create(self, travel_project: TravelProjectIn) -> TravelProject:
        return super().create(travel_project)
    
    async def add_place_to_project(self, project_id: int, place_ids: list[int]):
        self.check_places_limit(project_id, len(place_ids))
        
        api_result = await self.check_places_with_api(place_ids)
        if api_result["missing"]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Places not found in API: {api_result['missing']}"
            )
        
        for place_id in place_ids:
            self.check_place_exists_in_project(project_id, place_id)
        
        added_places = []
        for place_id in place_ids:
            place = self.place_repo.create({
                "external_id": place_id,
                "travel_project_id": project_id,
                "notes": None,
                "visited": False
            })
            added_places.append(place)
        
        return added_places if len(added_places) > 1 else added_places[0]
    
    async def get_project_places_with_api_data(self, project_id: int):
        places = self.place_repo.get_by_project_id(project_id)
        
        if not places:
            return []
        
        result = []
        for place in places:
            result.append({
                "id": place.id,
                "external_id": place.external_id,
                "notes": place.notes,
                "visited": place.visited
            })
        return result
    
    def update_place(self, project_id: int, place_id: int, update_data: dict):
        self.get_by_id(project_id)
        place = self.verify_place_belongs_to_project(project_id, place_id)
        
        updated_place = self.place_repo.update(place, update_data)
        
        if update_data.get("visited"):
            self.update_project_completion_status(project_id)
        
        return updated_place
    
    def delete(self, obj_id: int):
        project = self.get_by_id(obj_id)
        places = self.place_repo.get_by_project_id(obj_id)
        
        if any(place.visited for place in places):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete project with visited places"
            )
        
        # Delete all associated places first
        for place in places:
            self.place_repo.delete(place.id)
        
        return super().delete(obj_id)
    
    def get_place(self, project_id: int, place_id: int):
        self.get_by_id(project_id)
        return self.verify_place_belongs_to_project(project_id, place_id)