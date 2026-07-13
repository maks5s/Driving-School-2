from typing import Any

from sqlalchemy import String, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Testing(Base):
    __tablename__ = 'testing'

    id: Mapped[int] = mapped_column(primary_key=True)
    theme_id: Mapped[int] = mapped_column(ForeignKey('testing_theme.id'))
    question: Mapped[str] = mapped_column(String(500))
    options: Mapped[list[Any]] = mapped_column(JSONB)
    answer_id: Mapped[int]
    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
