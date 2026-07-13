"""moved theory and age to category

Revision ID: aab79b368bba
Revises: 02480f0c99dd
Create Date: 2026-05-08 22:13:05.884039

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "aab79b368bba"
down_revision: Union[str, None] = "02480f0c99dd"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "category",
        sa.Column("theory_lessons_amount", sa.Integer(), nullable=False),
    )
    op.add_column(
        "category",
        sa.Column("theory_lesson_duration", sa.Time(), nullable=False),
    )
    op.add_column(
        "category", sa.Column("age_to_get", sa.Integer(), nullable=False)
    )
    op.drop_column("category_transmission", "theory_lessons_amount")
    op.drop_column("category_transmission", "theory_lesson_duration")
    op.drop_column("category_transmission", "age_to_get")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        "category_transmission",
        sa.Column(
            "age_to_get", sa.INTEGER(), autoincrement=False, nullable=False
        ),
    )
    op.add_column(
        "category_transmission",
        sa.Column(
            "theory_lesson_duration",
            postgresql.TIME(),
            autoincrement=False,
            nullable=False,
        ),
    )
    op.add_column(
        "category_transmission",
        sa.Column(
            "theory_lessons_amount",
            sa.INTEGER(),
            autoincrement=False,
            nullable=False,
        ),
    )
    op.drop_column("category", "age_to_get")
    op.drop_column("category", "theory_lesson_duration")
    op.drop_column("category", "theory_lessons_amount")
