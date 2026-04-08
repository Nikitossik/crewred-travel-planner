from sqlalchemy.orm import Session
from typing import Any
from ..database import Base


class BaseRepository:
    model: Base

    def __init__(self, db: Session):
        self._db: Session = db

    @property
    def db(self) -> Session:
        return self._db

    def query(self):
        return self.db.query(self.model)

    def get(self, id: int | str):
        return self.query().filter(self.model.id == id).first()

    def get_multiple(self):
        return self.query().all()

    def create(self, model_data: dict[str, Any]):
        new_instance = self.model(**model_data)
        self.db.add(new_instance)
        self.db.commit()  
        self.db.refresh(new_instance)  

        return new_instance

    def update(self, db_model: Base, update_data: dict[str, Any]):
        for column in db_model.__table__.columns:
            if column.key in update_data.keys():
                setattr(db_model, column.key, update_data[column.key])

        self.db.commit()
        self.db.refresh(db_model)
        return db_model

    def delete(self, id):
        obj = self.db.query(self.model).get(id)
        self.db.delete(obj)
        self.db.commit()
        return obj

    def delete_instance(self, instance: Base):
        self.db.delete(instance)
        self.db.commit()
        return instance
