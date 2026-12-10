from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.local_government_model import LGAModel
    from post.models.post_model import PostModel
    from user.models.user_account_model import UserModel


class PostAddressModel(Base):
    __tablename__ = "post_addresses"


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
    street: Mapped[str] = mapped_column("street", pg.VARCHAR(225), nullable=False)
    city: Mapped[str] = mapped_column("city", pg.VARCHAR(225), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=lambda: datetime.now(timezone.utc)
    )
    lga_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("local_government_areas.id"),
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
    )
    post_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("posts.id"),
        nullable=False,
        unique=True,
    )
  
    user: Mapped["UserModel"] = relationship(back_populates="post_addresses", foreign_keys=[user_id])
    post: Mapped["PostModel"] = relationship(back_populates="address", foreign_keys=[post_id])
