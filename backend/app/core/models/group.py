from datetime import date, time

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from .base import Base

from typing import TYPE_CHECKING

from ..enums import GroupStudyStatus

if TYPE_CHECKING:
    from .user import User
    from .category import Category
    from .practice_group_study import PracticeGroupStudy
    from .study_plan import StudyPlan
    from .group_schedule import GroupSchedule


class Group(Base):
    __tablename__ = 'group'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    created_date: Mapped[date]
    category_id: Mapped[int] = mapped_column(ForeignKey('category.id'))
    instructor_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    study_status: Mapped[GroupStudyStatus] = mapped_column(
        PgEnum(GroupStudyStatus, name='group_study_status')
    )
    theory_lessons_amount: Mapped[int]
    theory_lesson_duration: Mapped[time]
    max_students: Mapped[int]

    category: Mapped["Category"] = relationship(back_populates="groups")
    instructor: Mapped["User"] = relationship(back_populates="groups")
    practice_group_studies: Mapped[list["PracticeGroupStudy"]] = relationship(back_populates="group")
    study_plans: Mapped[list["StudyPlan"]] = relationship(back_populates="group")
    group_schedules: Mapped[list["GroupSchedule"]] = relationship(back_populates="group")
