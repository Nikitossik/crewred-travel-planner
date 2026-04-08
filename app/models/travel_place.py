from __future__ import annotations

from ..database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Enum, Date, ForeignKey
from datetime import date

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .travel_project import TravelProject

class TravelPlace(Base):
    __tablename__ = "travel_places"

    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[int] = mapped_column(nullable=False)
    notes: Mapped[str] = mapped_column(String(255), nullable=True)
    visited: Mapped[bool] = mapped_column(nullable=False, default=False)
    
    travel_project_id: Mapped[int] = mapped_column(ForeignKey("travel_projects.id"))
    travel_project: Mapped["TravelProject"] = relationship(back_populates="places")