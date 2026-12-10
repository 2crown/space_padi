from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from base import Base


class UserOnboardingStateModel(Base):
    __tablename__ = "user_onboarding_states"

    id: Mapped[int] = mapped_column(
        pg.INTEGER, primary_key=True, index=True, autoincrement=True
    )
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID, nullable=False, unique=True, default=uuid4
    )
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    current_step: Mapped[str] = mapped_column(
        pg.VARCHAR(64), nullable=False, default="personal_address"
    )
    completed_steps: Mapped[list[str]] = mapped_column(
        pg.JSONB, nullable=False, default=list
    )
    is_complete: Mapped[bool] = mapped_column(
        pg.BOOLEAN, nullable=False, default=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        pg.TIMESTAMP(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
