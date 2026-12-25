from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, null
from base import Base
import sqlalchemy.dialects.postgresql as pg
from uuid import UUID, uuid4
from datetime import datetime, timezone
from typing import TYPE_CHECKING


if TYPE_CHECKING:
      from user.models.guest_message_reply_model import GuestMessageReplyModel



class GuestMessageModel(Base):
      __tablename__="guest_messages"
      
      id: Mapped[int] = mapped_column(
            pg.INTEGER, 
            primary_key=True, 
            index=True, 
            nullable=False, 
            autoincrement=True
            )
      public_id: Mapped[UUID] = mapped_column(pg.UUID, index=True, nullable=False, default=uuid4)
      guest_email: Mapped[str] = mapped_column(pg.VARCHAR, nullable=False)
      guest_name: Mapped[str] = mapped_column(pg.VARCHAR, nullable=False)
      guest_message: Mapped[str] = mapped_column(pg.TEXT, nullable=False)
      is_replied: Mapped[bool] = mapped_column(pg.BOOLEAN, default=False)
      created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True),nullable=False, default=lambda: datetime.now(timezone.utc))

      #Relationship
      guest_message_reply: Mapped["GuestMessageReplyModel"] = relationship(
            back_populates="guest_message",
            foreign_keys="GuestMessageReplyModel.guest_message_id"
      )