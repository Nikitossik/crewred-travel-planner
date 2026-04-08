from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
import httpx
from typing import Annotated

from ..services.travel_project import TravelProjectService
from ..schemas.travel_project import TravelProjectOut, TravelProjectIn, TravelProjectUpdate, AddPlaceToProjectRequest, TravelProjectResponse
from ..schemas.travel_place import TravelPlaceOut, TravelPlaceIn, TravelPlaceUpdate
from ..schemas.shared import PaginatedResponse, BaseQueryParams
from ..dependencies import get_db
from ..config import setting

travel_project_router = APIRouter(tags=["travel_project"], prefix="/travel-project")


@travel_project_router.get(
    "/external/places",
)
async def get_travel_projects(
    *,
    db: Session = Depends(get_db),
    ids: list[int] = Query(default=None, description="List of travel project IDs to filter by"),
):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{setting.EXTERNAL_API_BASE_URL}/api/v1/places", params={"ids": ids})
        response.raise_for_status()
        return response.json()
    

@travel_project_router.get(
    "/",
    response_model=PaginatedResponse[TravelProjectOut],
)
async def get_travel_projects(
    *,
    db: Session = Depends(get_db),
    query_params: Annotated[BaseQueryParams, Query()],
):
    return TravelProjectService(db).get_paginated(query_params)



@travel_project_router.get(
    "/{travel_project_id}",
    response_model=TravelProjectOut,
)
async def get_travel_project_by_id(
    *, travel_project_id: int, db: Session = Depends(get_db)
):
    return TravelProjectService(db).get_by_id(travel_project_id)


@travel_project_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=TravelProjectResponse,
)
async def create_travel_project(
    travel_project: TravelProjectIn, db: Session = Depends(get_db)
):
    service = TravelProjectService(db)
    return await service.create_with_places(travel_project, travel_project.place_ids)


@travel_project_router.put(
    "/{travel_project_id}",
    response_model=TravelProjectOut,
)
async def update_travel_project(
    travel_project_id: int, travel_project: TravelProjectUpdate, db: Session = Depends(get_db)
):
    return TravelProjectService(db).update(travel_project_id, travel_project)


@travel_project_router.delete(
    "/{travel_project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_travel_project(travel_project_id: int, db: Session = Depends(get_db)):
    return TravelProjectService(db).delete(travel_project_id)


@travel_project_router.get(
    "/{travel_project_id}/places",
)
async def get_project_places(
    travel_project_id: int, db: Session = Depends(get_db)
):
    service = TravelProjectService(db)
    return await service.get_project_places_with_api_data(travel_project_id)


@travel_project_router.post(
    "/{travel_project_id}/places",
    response_model=list[TravelPlaceOut],
)
async def add_place_to_project(
    travel_project_id: int, 
    request: AddPlaceToProjectRequest,
    db: Session = Depends(get_db)
):
    service = TravelProjectService(db)
    service.get_by_id(travel_project_id)
    return await service.add_place_to_project(travel_project_id, request.place_ids)


@travel_project_router.get(
    "/{travel_project_id}/places/{place_id}",
    response_model=TravelPlaceOut,
)
async def get_project_place(
    travel_project_id: int, 
    place_id: int,
    db: Session = Depends(get_db)
):
    service = TravelProjectService(db)
    return service.get_place(travel_project_id, place_id)


@travel_project_router.put(
    "/{travel_project_id}/places/{place_id}",
    response_model=TravelPlaceOut,
)
async def update_project_place(
    travel_project_id: int, 
    place_id: int,
    place_update: TravelPlaceUpdate,
    db: Session = Depends(get_db)
):
    service = TravelProjectService(db)
    update_data = place_update.model_dump(exclude_unset=True)
    return service.update_place(travel_project_id, place_id, update_data)

