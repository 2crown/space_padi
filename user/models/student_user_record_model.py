from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel


class StudentUserModel(Base):
    __tablename__ = "student_users"

    id: Mapped[int] = mapped_column(
        pg.INTEGER,
        primary_key=True,
        index=True,
        nullable=False,
        autoincrement=True,
    )
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID, index=True, nullable=False, unique=True, default=uuid4
    )
    institution_name: Mapped[str] = mapped_column(
        "institution_name", pg.VARCHAR(225), nullable=False
    )
    course_of_study: Mapped[Optional[str]] = mapped_column(
        "course_of_study", pg.VARCHAR(225), nullable=True
    )
    year_of_study: Mapped[str] = mapped_column(
        "year_of_study", pg.VARCHAR(225), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
            "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
        )
    updated_at: Mapped[datetime] = mapped_column(
            "updated_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
        )
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
    )
    user_account: Mapped["UserModel"] = relationship(back_populates="student_records", foreign_keys=[user_account_id])
