from sqlalchemy import ForeignKey, ForeignKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .category_transmission import CategoryTransmission
    from .user import User
    from .group import Group


class StudyPlan(Base):
    __tablename__ = 'study_plan'

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('user.id'), index=True)
    category_id: Mapped[int] = mapped_column()
    transmission_id: Mapped[int] = mapped_column()
    passed_theory: Mapped[bool]
    passed_practice: Mapped[bool]
    group_id: Mapped[int] = mapped_column(ForeignKey('group.id'))

    student: Mapped["User"] = relationship(back_populates="study_plans")
    category_transmission: Mapped["CategoryTransmission"] = relationship(back_populates="study_plans")
    group: Mapped["Group"] = relationship(back_populates="study_plans")

    __table_args__ = (
        ForeignKeyConstraint(
            ['category_id', 'transmission_id'],
            ['category_transmission.category_id', 'category_transmission.transmission_id']
        ),
    )
