"""add roles

Revision ID: 329638a6fb7f
Revises: 9e0ba0351797
Create Date: 2026-05-03 16:55:22.932598

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from core.config import settings

# revision identifiers, used by Alembic.
revision: str = "329638a6fb7f"
down_revision: Union[str, None] = "9e0ba0351797"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

admin = settings.roles.admin
instructor = settings.roles.instructor
student = settings.roles.student


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(f"""
        INSERT INTO "role" (name)
        VALUES 
            ('{admin}'),
            ('{instructor}'),
            ('{student}');
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(f"""
        DELETE FROM "role" WHERE name IN ('{student}', '{instructor}', '{admin}');
    """)
