from datetime import datetime

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User


class EmailVerification(Base):
    __tablename__ = 'email_verification'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'), index=True)
    token: Mapped[str] = mapped_column(String(36))
    issue_at: Mapped[datetime]

    user: Mapped["User"] = relationship(back_populates="email_verifications")
