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


class ReligiousPreference(str, Enum):
    christianity = "christianity"
    islam = "islam"
    taditional = "taditional"
    none = "none"
    other = "other"


class EnglishLanguageLevel(str, Enum):
    very_fluent = "very fluent"
    fluent = "fluent"
    poor = "poor"
    very_poor = "very poor"


class UserSocialPersonalPreferencesModel(Base):
    __tablename__ = "user_social_personal_preferences"
  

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
    english_language_level: Mapped[str] = mapped_column(
        "english_language_level",
        pg.ENUM(EnglishLanguageLevel),
        nullable=True,
        default=False,
    )
    indigenous_language_spoken: Mapped[str] = mapped_column(
        "indigenous_language_spoken", pg.VARCHAR(225), nullable=True
    )
    can_speak_nigerian_pidgin_english: Mapped[str] = mapped_column(
        "can_speak_nigerian_pidgin_english",
        pg.BOOLEAN,
        nullable=True,
        default=False,
    )
    hobbies: Mapped[str] = mapped_column("hobbies", pg.VARCHAR(225), nullable=False)
    social_media_profile_link: Mapped[str] = mapped_column(
        "social_media_profile_link", pg.VARCHAR(225), nullable=False
    )
    religious_preference: Mapped[bool] = mapped_column(
        "religious_preference", pg.ENUM(ReligiousPreference), nullable=True
    )
    ethnic_group_proference: Mapped[str] = mapped_column(
        "ethnic_group_preference", pg.VARCHAR(225), nullable=False, default=True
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
        back_populates="social_personal_preference", foreign_keys=[user_account_id]
    )