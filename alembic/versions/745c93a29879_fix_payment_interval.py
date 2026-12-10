"""fix_payment_interval

Revision ID: 745c93a29879
Revises: 9f0c4e940b0d
Create Date: 2026-12-09 23:06:42.729516

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '745c93a29879'
down_revision: Union[str, Sequence[str], None] = '9f0c4e940b0d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


preferred_rent_payment_intervals = postgresql.ENUM(
    'monthly',
    'annual',
    'biannual',
    name='preferredrentpaymentintervals',
    create_type=False,
)


def upgrade() -> None:
    """Upgrade schema."""
    preferred_rent_payment_intervals.create(op.get_bind(), checkfirst=True)
    op.add_column(
        'user_living_preferences',
        sa.Column(
            'preferred_rent_payment_interval',
            preferred_rent_payment_intervals,
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('user_living_preferences', 'preferred_rent_payment_interval')
    preferred_rent_payment_intervals.drop(op.get_bind(), checkfirst=True)
