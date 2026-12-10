from sqlalchemy.orm import Mapped, mapped_column, relationship
import sqlalchemy.dialects.postgresql as pg
from uuid import UUID
from database import Base
from datetime import datetime, timezone
from sqlalchemy import Table, Column, ForeignKey
from base import Base
from typing import TYPE_CHECKING


if TYPE_CHECKING:
      from user.models.user_account_model import UserModel

user_indigenouse_language_links = Table(
     
      "user_language_links",
      Base.metadata,
      Column(
            "id",
            pg.INTEGER,
            primary_key=True,
            index=True,
            autoincrement=True,
            nullable=False
            ),
      
      Column(
            "user_account_id",
            pg.INTEGER,
            ForeignKey("user_accounts.id", ondelete="CASCADE"),
            nullable=False,
            primary_key=True,
            index=True
      ),
      
      Column(
            "indigenous_language_id",
            pg.INTEGER,
            ForeignKey("indigenous_languages.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
            primary_key=True
      ),
      
)


class IndigenousLanguagesModel(Base):
      __tablename__="indigenous_languages"
      
      id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, nullable=False)
      public_id: Mapped[UUID] = mapped_column(pg.UUID, index=True, nullable=False)
      code: Mapped[str] = mapped_column(pg.VARCHAR(8), index=True)
      name: Mapped[str] = mapped_column(pg.VARCHAR(225), index=True, nullable=False)
      created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
      updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
      
      users: Mapped[list["UserModel"]] = relationship(
            back_populates="indigenous_languages",
            secondary=user_indigenouse_language_links)
      

