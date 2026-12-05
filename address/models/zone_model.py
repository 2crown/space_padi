from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.state_model import StateModel


class ZoneModel(Base):
    __tablename__ = "zones"
  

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
    code: Mapped[str] = mapped_column("code", pg.VARCHAR(225), unique=True, nullable=False)
    name: Mapped[str] = mapped_column("name", pg.VARCHAR(225), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc)
    )
    states: Mapped[list["StateModel"]] = relationship(back_populates="zone", foreign_keys="StateModel.zone_id")