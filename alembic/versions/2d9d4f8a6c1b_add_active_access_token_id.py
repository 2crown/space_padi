"""add active access token id

Revision ID: 2d9d4f8a6c1b
Revises: ac7a345c340a
Create Date: 2026-12-07 11:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "2d9d4f8a6c1b"
down_revision: Union[str, Sequence[str], None] = "ac7a345c340a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "user_accounts",
        sa.Column("active_access_token_id", sa.UUID(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("user_accounts", "active_access_token_id")
