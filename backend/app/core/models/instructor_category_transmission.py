from sqlalchemy import ForeignKey, ForeignKeyConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .category_transmission import CategoryTransmission
    from .user import User


class InstructorCategoryTransmission(Base):
    __tablename__ = 'instructor_category_transmission'

    instructor_id: Mapped[int] = mapped_column(
        ForeignKey('user.id'),
        primary_key=True
    )
    category_id: Mapped[int] = mapped_column(primary_key=True)
    transmission_id: Mapped[int] = mapped_column(primary_key=True)

    instructor: Mapped["User"] = relationship(back_populates="instructor_category_transmissions")
    category_transmission: Mapped["CategoryTransmission"] = relationship(
        back_populates="instructor_category_transmissions"
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ['category_id', 'transmission_id'],
            ['category_transmission.category_id', 'category_transmission.transmission_id']
        ),
    )
