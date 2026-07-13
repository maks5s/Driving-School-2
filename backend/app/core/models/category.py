from datetime import time

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .category_transmission import CategoryTransmission
    from .group import Group


class Category(Base):
    __tablename__ = 'category'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    theory_lessons_amount: Mapped[int]
    theory_lesson_duration: Mapped[time]
    age_to_get: Mapped[int]

    category_transmissions: Mapped[list["CategoryTransmission"]] = relationship(back_populates="category")
    groups: Mapped[list["Group"]] = relationship(back_populates="category")
