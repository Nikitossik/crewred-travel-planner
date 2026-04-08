from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ..services.travel_project import TravelProjectService
from ..schemas.travel_project import TravelProjectOut, TravelProjectIn
from ..schemas.shared import PaginatedResponse
from ..dependencies import get_db

travel_project_router = APIRouter(tags=["travel_project"], prefix="/project")

@travel_project_router.get(
    "/",
    response_model=list[TravelProjectOut],
)
async def get_travel_projects(
    *,
    db: Session = Depends(get_db),
):
    return TravelProjectService(db).get_all()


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
    response_model=TravelProjectOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_travel_project(
    travel_project: TravelProjectIn, db: Session = Depends(get_db)
):
    return TravelProjectService(db).create(travel_project)


@travel_project_router.put(
    "/{travel_project_id}",
    response_model=TravelProjectOut,
)
async def update_travel_project(
    travel_project_id: int, travel_project: TravelProjectIn, db: Session = Depends(get_db)
):
    return TravelProjectService(db).update(travel_project_id, travel_project)


@travel_project_router.delete(
    "/{travel_project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_travel_project(travel_project_id: int, db: Session = Depends(get_db)):
    return TravelProjectService(db).delete(travel_project_id)
