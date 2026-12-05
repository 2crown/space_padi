from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.local_government_model import LGAModel
    from address.models.zone_model import ZoneModel


class StateModel(Base):
    __tablename__ = "_states"
  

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
        "updated_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc)
    )
    zone_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("zones.id"),
        nullable=False,
    )
    zone: Mapped["ZoneModel"] = relationship(back_populates="states", foreign_keys=[zone_id])
    local_government_areas: Mapped[list["LGAModel"]] = relationship(
        back_populates="state", foreign_keys="LGAModel.state_id"
    )