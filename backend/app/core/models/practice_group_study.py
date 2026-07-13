from datetime import time

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .group import Group
    from .transmission import Transmission


class PracticeGroupStudy(Base):
    __tablename__ = 'practice_group_study'

    group_id: Mapped[int] = mapped_column(
        ForeignKey('group.id'),
        primary_key=True
    )
    transmission_id: Mapped[int] = mapped_column(
        ForeignKey('transmission.id'),
        primary_key=True
    )
    practice_lessons_amount: Mapped[int]
    practice_lesson_duration: Mapped[time]

    group: Mapped["Group"] = relationship(back_populates="practice_group_studies")
    transmission: Mapped["Transmission"] = relationship(back_populates="practice_group_studies")
