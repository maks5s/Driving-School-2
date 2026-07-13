from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .category_transmission import CategoryTransmission
    from .practice_group_study import PracticeGroupStudy


class Transmission(Base):
    __tablename__ = 'transmission'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    category_transmissions: Mapped[list["CategoryTransmission"]] = relationship(back_populates="transmission")
    practice_group_studies: Mapped[list["PracticeGroupStudy"]] = relationship(back_populates="transmission")
