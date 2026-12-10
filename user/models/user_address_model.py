from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.local_government_model import LGAModel
    from user.models.user_account_model import UserModel
    


class UserAddressModel(Base):
    __tablename__ = "user_addresses"

    id: Mapped[int] = mapped_column(
        pg.INTEGER, primary_key=True, index=True, autoincrement=True
    )
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID, index=True, nullable=False, unique=True, default=uuid4
    )
    street: Mapped[str] = mapped_column(pg.VARCHAR(225), nullable=False)
    city: Mapped[str] = mapped_column(pg.VARCHAR(225), nullable=False)
    is_primary: Mapped[bool] = mapped_column(
        pg.BOOLEAN, nullable=False, default=False
    )
    lga_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("local_government_areas.id"),
        nullable=False,
    )
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc)
    )

    user_account: Mapped["UserModel"] = relationship(back_populates="addresses", foreign_keys=[user_account_id])
    lga: Mapped["LGAModel"] = relationship(back_populates="user_address", foreign_keys=[lga_id])
