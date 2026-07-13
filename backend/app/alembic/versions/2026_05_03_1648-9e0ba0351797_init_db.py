"""init db

Revision ID: 9e0ba0351797
Revises:
Create Date: 2026-05-03 16:48:14.779142

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "9e0ba0351797"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "cabinet",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cabinet")),
        sa.UniqueConstraint("name", name=op.f("uq_cabinet_name")),
    )
    op.create_table(
        "category",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_category")),
        sa.UniqueConstraint("name", name=op.f("uq_category_name")),
    )
    op.create_table(
        "role",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_role")),
        sa.UniqueConstraint("name", name=op.f("uq_role_name")),
    )
    op.create_table(
        "testing",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("question_uk", sa.String(length=255), nullable=False),
        sa.Column("question_en", sa.String(length=255), nullable=False),
        sa.Column(
            "options", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("answer_id", sa.Integer(), nullable=False),
        sa.Column("image_url", sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_testing")),
    )
    op.create_table(
        "transmission",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_transmission")),
        sa.UniqueConstraint("name", name=op.f("uq_transmission_name")),
    )
    op.create_table(
        "category_transmission",
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("transmission_id", sa.Integer(), nullable=False),
        sa.Column("theory_lessons_amount", sa.Integer(), nullable=False),
        sa.Column("practice_lessons_amount", sa.Integer(), nullable=False),
        sa.Column("theory_lesson_duration", sa.Time(), nullable=False),
        sa.Column("practice_lesson_duration", sa.Time(), nullable=False),
        sa.Column("age_to_get", sa.Integer(), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["category.id"],
            name=op.f("fk_category_transmission_category_id_category"),
        ),
        sa.ForeignKeyConstraint(
            ["transmission_id"],
            ["transmission.id"],
            name=op.f("fk_category_transmission_transmission_id_transmission"),
        ),
        sa.PrimaryKeyConstraint(
            "category_id",
            "transmission_id",
            name=op.f("pk_category_transmission"),
        ),
    )
    op.create_table(
        "user",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("first_name", sa.String(length=50), nullable=False),
        sa.Column("last_name", sa.String(length=50), nullable=False),
        sa.Column("patronymic", sa.String(length=50), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_email_verified", sa.Boolean(), nullable=False),
        sa.Column("birthday", sa.Date(), nullable=False),
        sa.Column("hashed_password", sa.String(length=60), nullable=False),
        sa.Column("role_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["role_id"], ["role.id"], name=op.f("fk_user_role_id_role")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user")),
    )
    op.create_index(op.f("ix_user_email"), "user", ["email"], unique=True)
    op.create_table(
        "email_verification",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("token", sa.String(length=36), nullable=False),
        sa.Column("issue_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["user.id"],
            name=op.f("fk_email_verification_user_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_email_verification")),
    )
    op.create_index(
        op.f("ix_email_verification_user_id"),
        "email_verification",
        ["user_id"],
        unique=False,
    )
    op.create_table(
        "group",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("created_date", sa.Date(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("instructor_id", sa.Integer(), nullable=False),
        sa.Column(
            "study_status",
            postgresql.ENUM(
                "CREATED", "STUDYING", "FINISHED", name="group_study_status"
            ),
            nullable=False,
        ),
        sa.Column("theory_lessons_amount", sa.Integer(), nullable=False),
        sa.Column("theory_lesson_duration", sa.Time(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["category.id"],
            name=op.f("fk_group_category_id_category"),
        ),
        sa.ForeignKeyConstraint(
            ["instructor_id"],
            ["user.id"],
            name=op.f("fk_group_instructor_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group")),
        sa.UniqueConstraint("name", name=op.f("uq_group_name")),
    )
    op.create_table(
        "instructor_category_transmission",
        sa.Column("instructor_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("transmission_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id", "transmission_id"],
            [
                "category_transmission.category_id",
                "category_transmission.transmission_id",
            ],
            name=op.f(
                "fk_instructor_category_transmission_category_id_category_transmission"
            ),
        ),
        sa.ForeignKeyConstraint(
            ["instructor_id"],
            ["user.id"],
            name=op.f(
                "fk_instructor_category_transmission_instructor_id_user"
            ),
        ),
        sa.PrimaryKeyConstraint(
            "instructor_id",
            "category_id",
            "transmission_id",
            name=op.f("pk_instructor_category_transmission"),
        ),
    )
    op.create_table(
        "study_request",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column(
            "request_status",
            postgresql.ENUM(
                "ACCEPTED", "REJECTED", "PENDING", name="study_request_status"
            ),
            nullable=False,
        ),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("transmission_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id", "transmission_id"],
            [
                "category_transmission.category_id",
                "category_transmission.transmission_id",
            ],
            name=op.f("fk_study_request_category_id_category_transmission"),
        ),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["user.id"],
            name=op.f("fk_study_request_student_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_study_request")),
    )
    op.create_index(
        op.f("ix_study_request_student_id"),
        "study_request",
        ["student_id"],
        unique=False,
    )
    op.create_table(
        "vehicle",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("brand", sa.String(length=50), nullable=False),
        sa.Column("model", sa.String(length=50), nullable=False),
        sa.Column("manufacture_year", sa.Integer(), nullable=False),
        sa.Column("license_plate", sa.String(length=20), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("transmission_id", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id", "transmission_id"],
            [
                "category_transmission.category_id",
                "category_transmission.transmission_id",
            ],
            name=op.f("fk_vehicle_category_id_category_transmission"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_vehicle")),
    )
    op.create_index(
        op.f("ix_vehicle_license_plate"),
        "vehicle",
        ["license_plate"],
        unique=True,
    )
    op.create_table(
        "group_schedule",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("cabinet_id", sa.Integer(), nullable=False),
        sa.Column("instructor_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["cabinet_id"],
            ["cabinet.id"],
            name=op.f("fk_group_schedule_cabinet_id_cabinet"),
        ),
        sa.ForeignKeyConstraint(
            ["group_id"],
            ["group.id"],
            name=op.f("fk_group_schedule_group_id_group"),
        ),
        sa.ForeignKeyConstraint(
            ["instructor_id"],
            ["user.id"],
            name=op.f("fk_group_schedule_instructor_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_group_schedule")),
    )
    op.create_index(
        op.f("ix_group_schedule_date"),
        "group_schedule",
        ["date"],
        unique=False,
    )
    op.create_index(
        op.f("ix_group_schedule_end_time"),
        "group_schedule",
        ["end_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_group_schedule_start_time"),
        "group_schedule",
        ["start_time"],
        unique=False,
    )
    op.create_table(
        "practice_group_study",
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.Column("transmission_id", sa.Integer(), nullable=False),
        sa.Column("practice_lessons_amount", sa.Integer(), nullable=False),
        sa.Column("practice_lesson_duration", sa.Time(), nullable=False),
        sa.ForeignKeyConstraint(
            ["group_id"],
            ["group.id"],
            name=op.f("fk_practice_group_study_group_id_group"),
        ),
        sa.ForeignKeyConstraint(
            ["transmission_id"],
            ["transmission.id"],
            name=op.f("fk_practice_group_study_transmission_id_transmission"),
        ),
        sa.PrimaryKeyConstraint(
            "group_id", "transmission_id", name=op.f("pk_practice_group_study")
        ),
    )
    op.create_table(
        "practice_schedule",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column("instructor_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("vehicle_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["instructor_id"],
            ["user.id"],
            name=op.f("fk_practice_schedule_instructor_id_user"),
        ),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["user.id"],
            name=op.f("fk_practice_schedule_student_id_user"),
        ),
        sa.ForeignKeyConstraint(
            ["vehicle_id"],
            ["vehicle.id"],
            name=op.f("fk_practice_schedule_vehicle_id_vehicle"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_practice_schedule")),
    )
    op.create_index(
        op.f("ix_practice_schedule_date"),
        "practice_schedule",
        ["date"],
        unique=False,
    )
    op.create_index(
        op.f("ix_practice_schedule_end_time"),
        "practice_schedule",
        ["end_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_practice_schedule_start_time"),
        "practice_schedule",
        ["start_time"],
        unique=False,
    )
    op.create_table(
        "study_plan",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("transmission_id", sa.Integer(), nullable=False),
        sa.Column("passed_theory", sa.Boolean(), nullable=False),
        sa.Column("passed_practice", sa.Boolean(), nullable=False),
        sa.Column("group_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id", "transmission_id"],
            [
                "category_transmission.category_id",
                "category_transmission.transmission_id",
            ],
            name=op.f("fk_study_plan_category_id_category_transmission"),
        ),
        sa.ForeignKeyConstraint(
            ["group_id"],
            ["group.id"],
            name=op.f("fk_study_plan_group_id_group"),
        ),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["user.id"],
            name=op.f("fk_study_plan_student_id_user"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_study_plan")),
    )
    op.create_index(
        op.f("ix_study_plan_student_id"),
        "study_plan",
        ["student_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_study_plan_student_id"), table_name="study_plan")
    op.drop_table("study_plan")
    op.drop_index(
        op.f("ix_practice_schedule_start_time"), table_name="practice_schedule"
    )
    op.drop_index(
        op.f("ix_practice_schedule_end_time"), table_name="practice_schedule"
    )
    op.drop_index(
        op.f("ix_practice_schedule_date"), table_name="practice_schedule"
    )
    op.drop_table("practice_schedule")
    op.drop_table("practice_group_study")
    op.drop_index(
        op.f("ix_group_schedule_start_time"), table_name="group_schedule"
    )
    op.drop_index(
        op.f("ix_group_schedule_end_time"), table_name="group_schedule"
    )
    op.drop_index(op.f("ix_group_schedule_date"), table_name="group_schedule")
    op.drop_table("group_schedule")
    op.drop_index(op.f("ix_vehicle_license_plate"), table_name="vehicle")
    op.drop_table("vehicle")
    op.drop_index(
        op.f("ix_study_request_student_id"), table_name="study_request"
    )
    op.drop_table("study_request")
    op.drop_table("instructor_category_transmission")
    op.drop_table("group")
    op.drop_index(
        op.f("ix_email_verification_user_id"), table_name="email_verification"
    )
    op.drop_table("email_verification")
    op.drop_index(op.f("ix_user_email"), table_name="user")
    op.drop_table("user")
    op.drop_table("category_transmission")
    op.drop_table("transmission")
    op.drop_table("testing")
    op.drop_table("role")
    op.drop_table("category")
    op.drop_table("cabinet")
