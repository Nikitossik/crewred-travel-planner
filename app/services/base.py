from typing import Generic, TypeVar, Type, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from pydantic import BaseModel
from ..schemas.shared import BaseQueryParams, PaginatedResponse

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType")


class BaseService(Generic[ModelType, CreateSchemaType]):

    def __init__(self, db: Session, model_cls: Type[ModelType], repo):
        self.db = db
        self.model_cls = model_cls
        self.repo = repo

    def get_all(self) -> list[ModelType]:
        return self.repo.get_multiple()

    def get_paginated(
        self,
        params: BaseQueryParams,
    ) -> PaginatedResponse[ModelType]:
        query = self.repo.query()

        query = self.apply_filters(query, params)
        query = self.apply_sorting(query, params)

        total = query.count()

        items = (
                query.offset((params.page - 1) * params.pageSize)
                .limit(params.pageSize)
                .all()
            )

        return PaginatedResponse(
            page=params.page,
            page_size=params.pageSize,
            total=total,
            items=items,
        )

    def apply_filters(self, query, params):
        return query

    def apply_sorting(self, query, params):
        if params.sort_by:
            column = getattr(self.repo.model, params.sort_by, None)
            if column is not None:
                if params.desc:
                    column = column.desc()
                query = query.order_by(column)
        return query

    def get_by_id(self, obj_id: int) -> ModelType:
        obj = self.repo.get(obj_id)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model_cls.__name__} with id {obj_id} not found",
            )
        return obj

    def create(self, obj_in: Any) -> ModelType:
        obj_data = obj_in

        if isinstance(obj_in, BaseModel):
            obj_data = obj_data.model_dump()

        return self.repo.create(obj_data)

    def update(self, obj_id: int, obj_in: Any) -> ModelType:
        obj_data = obj_in

        if isinstance(obj_in, BaseModel):
            obj_data = obj_data.model_dump()

        obj = self.get_by_id(obj_id)
        return self.repo.update(obj, obj_data)

    def delete(self, obj_id: int):
        obj = self.get_by_id(obj_id)
        self.repo.delete_instance(obj)
