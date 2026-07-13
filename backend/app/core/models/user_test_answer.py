from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class UserTestAnswer(Base):
    __tablename__ = 'user_test_answer'
    __table_args__ = (
        UniqueConstraint('user_id', 'test_id'),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    test_id: Mapped[int] = mapped_column(ForeignKey('testing.id', ondelete='CASCADE'))
    theme_id: Mapped[int] = mapped_column(ForeignKey('testing_theme.id', ondelete='CASCADE'))
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id', ondelete='CASCADE'))
    correct: Mapped[bool]
