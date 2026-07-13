from sqlalchemy import ForeignKey, ForeignKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from .base import Base

from typing import TYPE_CHECKING

from ..enums import StudyRequestStatus

if TYPE_CHECKING:
    from .category_transmission import CategoryTransmission
    from .user import User


class StudyRequest(Base):
    __tablename__ = 'study_request'

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('user.id'), index=True)
    request_status: Mapped[StudyRequestStatus] = mapped_column(
        PgEnum(StudyRequestStatus, name='study_request_status')
    )
    category_id: Mapped[int] = mapped_column()
    transmission_id: Mapped[int] = mapped_column()

    student: Mapped["User"] = relationship(back_populates="study_requests")
    category_transmission: Mapped["CategoryTransmission"] = relationship(back_populates="study_requests")

    __table_args__ = (
        ForeignKeyConstraint(
            ['category_id', 'transmission_id'],
            ['category_transmission.category_id', 'category_transmission.transmission_id']
        ),
    )
