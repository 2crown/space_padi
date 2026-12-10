from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.post_address import PostAddressModel
    from address.models.state_model import StateModel
    from user.models.user_address_model import UserAddressModel


class LGAModel(Base):
    __tablename__ = "local_government_areas"
    __table_args__ = {"extend_existing": True}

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
    code: Mapped[str] = mapped_column("code", pg.VARCHAR(225), nullable=False, unique=True)
    name: Mapped[str] = mapped_column("name", pg.VARCHAR(225), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default=datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc)
    )
    state_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("_states.id"),
        nullable=False,
    )
    
    
    state: Mapped["StateModel"] = relationship(
        back_populates="local_government_areas", foreign_keys=[state_id]
    )
    user_address: Mapped["UserAddressModel"] = relationship(back_populates="lga", foreign_keys="UserAddressModel.lga_id")
   
 