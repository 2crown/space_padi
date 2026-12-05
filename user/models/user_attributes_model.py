from typing import TYPE_CHECKING
from uuid import UUID, uuid4
from datetime import datetime, timezone

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
import sqlalchemy.dialects.postgresql as pg
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel


class UserAttributesModel(Base):
    __tablename__ = "user_attributes"
   
    id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, autoincrement=True)
    public_id: Mapped[UUID] = mapped_column(
            pg.UUID, 
            index=True,
            nullable=False, 
            unique=True,
            default=uuid4
        ) 
    


    is_fully_verified: Mapped[bool] = mapped_column(pg.BOOLEAN, default=False)
    email_is_verified: Mapped[bool] = mapped_column(pg.BOOLEAN, nullable=True, default=False)
    is_subscribed: Mapped[bool] = mapped_column(pg.BOOLEAN, default=False)
    is_completed_registration: Mapped[bool] = mapped_column(pg.BOOLEAN, default=False)
    remember_token: Mapped[str] = mapped_column(pg.VARCHAR(225), nullable=True)
    user_national_identification_number_is_verified: Mapped[bool] = mapped_column(pg.BOOLEAN, nullable=False, default=False)
    email_is_verified_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
        unique=True,
    )
    user_account: Mapped["UserModel"] = relationship(back_populates="attributes", foreign_keys=[user_account_id])


