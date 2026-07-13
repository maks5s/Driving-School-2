import datetime
from datetime import time

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User
    from .vehicle import Vehicle


class PracticeSchedule(Base):
    __tablename__ = 'practice_schedule'

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[datetime.date] = mapped_column(index=True)
    start_time: Mapped[time] = mapped_column(index=True)
    end_time: Mapped[time] = mapped_column(index=True)
    instructor_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    student_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    vehicle_id: Mapped[int] = mapped_column(ForeignKey('vehicle.id'))

    instructor: Mapped["User"] = relationship(
        back_populates="instructor_practice_schedules",
        foreign_keys=[instructor_id]
    )
    student: Mapped["User"] = relationship(
        back_populates="student_practice_schedules",
        foreign_keys=[student_id]
    )
    vehicle: Mapped["Vehicle"] = relationship(back_populates="practice_schedules")
