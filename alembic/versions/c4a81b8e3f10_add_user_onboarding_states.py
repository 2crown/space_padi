"""add user onboarding state

Revision ID: c4a81b8e3f10
Revises: 99c945e37b7e
Create Date: 2026-12-10 18:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "c4a81b8e3f10"
down_revision: Union[str, Sequence[str], None] = "99c945e37b7e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_onboarding_states",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column(
            "public_id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
        ),
        sa.Column("user_account_id", sa.Integer(), nullable=False),
        sa.Column(
            "current_step",
            sa.String(length=64),
            server_default="personal_address",
            nullable=False,
        ),
        sa.Column(
            "completed_steps",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=False,
        ),
        sa.Column(
            "is_complete",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_account_id"], ["user_accounts.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("public_id"),
        sa.UniqueConstraint("user_account_id"),
    )
    op.create_index(
        op.f("ix_user_onboarding_states_id"),
        "user_onboarding_states",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_onboarding_states_user_account_id"),
        "user_onboarding_states",
        ["user_account_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_user_onboarding_states_user_account_id"),
        table_name="user_onboarding_states",
    )
    op.drop_index(
        op.f("ix_user_onboarding_states_id"),
        table_name="user_onboarding_states",
    )
    op.drop_table("user_onboarding_states")
