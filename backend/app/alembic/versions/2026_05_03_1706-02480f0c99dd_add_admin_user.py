"""add admin user

Revision ID: 02480f0c99dd
Revises: 329638a6fb7f
Create Date: 2026-05-03 17:06:12.691379

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from auth.utils import hash_password
from core.config import settings

# revision identifiers, used by Alembic.
revision: str = "02480f0c99dd"
down_revision: Union[str, None] = "329638a6fb7f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

admin_role = settings.roles.admin


def upgrade() -> None:
    """Upgrade schema."""
    hashed_password = hash_password('admin')
    email = settings.working_info.admin_email_example

    op.execute(f"""
        INSERT INTO "user" 
            (email, first_name, last_name, is_active, is_email_verified, birthday, hashed_password, role_id)
        VALUES 
            ('{email}', 'admin', 'admin', TRUE, TRUE, '01-01-1990', '{hashed_password}', 
                (SELECT id FROM role WHERE name = '{admin_role}')
            );
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(f"""
        DELETE FROM "user" WHERE role_id = (SELECT id FROM role WHERE name = '{admin_role}');
    """)
