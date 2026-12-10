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


class PreferredRentPaymentIntervals(str, Enum):
    monthly ="monthly"
    annual = "annual"
    biannual = "biannual"

class FurnishedState(str, Enum):
    furnished = "furnished"
    semi_furnished = "semi-furnished"
    unfurnished = "unfurnished"


class UserLivingPreferencesModel(Base):
    __tablename__ = "user_living_preferences"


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
    preferred_location_or_neighbourhood: Mapped[str] = mapped_column(
        "preferred_location_or_neighbourhood", pg.VARCHAR(225), nullable=True
    )
    
    preferred_rent_payment_interval: Mapped[str] = mapped_column(
        pg.ENUM(PreferredRentPaymentIntervals), nullable=False)
    
    
    required_furnished_state: Mapped[str] = mapped_column(
        "required_furnished_state", pg.ENUM(FurnishedState), nullable=False
    )
    preferred_number_of_co_renter: Mapped[int] = mapped_column(
        "preferred_number_of_co_renters", pg.NUMERIC, nullable=False
    )
    prefer_shared_bathroom: Mapped[bool] = mapped_column(
        "required_shared_bathroom", pg.BOOLEAN, nullable=False, default=False
    )
    require_parking_lots: Mapped[bool] = mapped_column(
        "require_parking_lots", pg.BOOLEAN, nullable=False, default=False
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
        back_populates="living_preference", foreign_keys=[user_account_id]
    )