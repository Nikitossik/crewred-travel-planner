import uvicorn
from fastapi import FastAPI
from app.routes.travel_project import travel_project_router
from app.database import Base, engine

Base.metadata.create_all(engine)

app = FastAPI()

app.include_router(travel_project_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
