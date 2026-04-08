from __future__ import annotations

from ..database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Enum, Date
from datetime import date

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .travel_place import TravelPlace

class TravelProject(Base):
    __tablename__ = "travel_projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=True)
    completed: Mapped[bool] = mapped_column(nullable=False, default=False)
    
    places: Mapped[list["TravelPlace"]] = relationship(back_populates="travel_project")