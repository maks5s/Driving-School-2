import datetime
from datetime import time

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .group import Group
    from .cabinet import Cabinet
    from .user import User


class GroupSchedule(Base):
    __tablename__ = 'group_schedule'

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[datetime.date] = mapped_column(index=True)
    start_time: Mapped[time] = mapped_column(index=True)
    end_time: Mapped[time] = mapped_column(index=True)
    group_id: Mapped[int] = mapped_column(ForeignKey('group.id'))
    cabinet_id: Mapped[int] = mapped_column(ForeignKey('cabinet.id'))
    instructor_id: Mapped[int] = mapped_column(ForeignKey('user.id'))

    group: Mapped["Group"] = relationship(back_populates="group_schedules")
    cabinet: Mapped["Cabinet"] = relationship(back_populates="group_schedules")
    instructor: Mapped["User"] = relationship(back_populates="group_schedules")
