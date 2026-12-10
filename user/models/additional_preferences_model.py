from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel


class PrefreferredGenderOfCorenters(str, Enum):
    male = "male"
    female = "female"
    no_preference = "no preference"


class AgeRangeOfPreferredCoRenter(str, Enum):
    range_18_25 = "18-25"
    ranger_26_35 = "26-35"
    range_36_45 = "36-45"
    range_46_above = "46+"


class UtilitySharingPreferences(str, Enum):
    split_equally = "split equally"
    based_on_usage = "based on usage"
    included_in_rent = "included in rent"


class UserAdditionalPreferencesModel(Base):
    __tablename__ = "user_additional_preferences"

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
    age_range_of_preferred_co_renters: Mapped[str] = mapped_column(
        "age_range_of_preferred_co_renters",
        pg.ENUM(AgeRangeOfPreferredCoRenter),
        nullable=False,
    )
    utility_sharing_preferences: Mapped[str] = mapped_column(
        "utility_sharing_preference",
        pg.ENUM(UtilitySharingPreferences),
        nullable=False,
    )
    preferred_gender_of_co_renters: Mapped[str] = mapped_column(
        "preferred_gender_of_co_renters",
        pg.ENUM(PrefreferredGenderOfCorenters),
        nullable=False,
    )
    shared_space_expectations: Mapped[str] = mapped_column(
        "shared_space_expectations", pg.TEXT(), nullable=True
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
        unique=True,
    )
    user_account: Mapped["UserModel"] = relationship(
        back_populates="additional_preference", foreign_keys=[user_account_id]
    )