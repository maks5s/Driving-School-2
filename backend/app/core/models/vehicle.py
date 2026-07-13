from sqlalchemy import String, ForeignKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .category_transmission import CategoryTransmission
    from .practice_schedule import PracticeSchedule


class Vehicle(Base):
    __tablename__ = 'vehicle'

    id: Mapped[int] = mapped_column(primary_key=True)
    brand: Mapped[str] = mapped_column(String(50))
    model: Mapped[str] = mapped_column(String(50))
    manufacture_year: Mapped[int]
    license_plate: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    category_id: Mapped[int] = mapped_column()
    transmission_id: Mapped[int] = mapped_column()
    is_active: Mapped[bool]

    category_transmission: Mapped["CategoryTransmission"] = relationship(back_populates="vehicles")
    practice_schedules: Mapped[list["PracticeSchedule"]] = relationship(back_populates="vehicle")

    __table_args__ = (
        ForeignKeyConstraint(
            ['category_id', 'transmission_id'],
            ['category_transmission.category_id', 'category_transmission.transmission_id']
        ),
    )
