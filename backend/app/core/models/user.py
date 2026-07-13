from datetime import date

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .role import Role
    from .email_verification import EmailVerification
    from .study_request import StudyRequest
    from .group import Group
    from .study_plan import StudyPlan
    from .group_schedule import GroupSchedule
    from .instructor_category_transmission import InstructorCategoryTransmission
    from .practice_schedule import PracticeSchedule


class User(Base):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    patronymic: Mapped[str | None] = mapped_column(String(50))
    is_active: Mapped[bool]
    is_email_verified: Mapped[bool]
    birthday: Mapped[date]
    hashed_password: Mapped[str] = mapped_column(String(60))
    role_id: Mapped[int] = mapped_column(ForeignKey('role.id'))

    role: Mapped["Role"] = relationship(back_populates="users")
    email_verifications: Mapped[list["EmailVerification"]] = relationship(back_populates="user")
    study_requests: Mapped[list["StudyRequest"]] = relationship(back_populates="student")
    groups: Mapped[list["Group"]] = relationship(back_populates="instructor")
    study_plans: Mapped[list["StudyPlan"]] = relationship(back_populates="student")
    group_schedules: Mapped[list["GroupSchedule"]] = relationship(back_populates="instructor")
    instructor_category_transmissions: Mapped[list["InstructorCategoryTransmission"]] = relationship(
        back_populates="instructor"
    )
    instructor_practice_schedules: Mapped[list["PracticeSchedule"]] = relationship(
        back_populates="instructor",
        foreign_keys="PracticeSchedule.instructor_id"
    )
    student_practice_schedules: Mapped[list["PracticeSchedule"]] = relationship(
        back_populates="student",
        foreign_keys="PracticeSchedule.student_id"
    )
