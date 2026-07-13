from datetime import time

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .category import Category
    from .transmission import Transmission
    from .study_request import StudyRequest
    from .instructor_category_transmission import InstructorCategoryTransmission
    from .study_plan import StudyPlan
    from .vehicle import Vehicle


class CategoryTransmission(Base):
    __tablename__ = 'category_transmission'

    category_id: Mapped[int] = mapped_column(
        ForeignKey('category.id'),
        primary_key=True
    )
    transmission_id: Mapped[int] = mapped_column(
        ForeignKey('transmission.id'),
        primary_key=True
    )
    practice_lessons_amount: Mapped[int]
    practice_lesson_duration: Mapped[time]
    description: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool]

    category: Mapped["Category"] = relationship(back_populates="category_transmissions")
    transmission: Mapped["Transmission"] = relationship(back_populates="category_transmissions")
    study_requests: Mapped[list["StudyRequest"]] = relationship(back_populates="category_transmission")
    instructor_category_transmissions: Mapped[list["InstructorCategoryTransmission"]] = relationship(
        back_populates="category_transmission"
    )
    study_plans: Mapped[list["StudyPlan"]] = relationship(back_populates="category_transmission")
    vehicles: Mapped[list["Vehicle"]] = relationship(back_populates="category_transmission")
