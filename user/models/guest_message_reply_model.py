from sqlalchemy.orm import Mapped, mapped_column, relationship
import sqlalchemy.dialects.postgresql as pg
from uuid import UUID, uuid4
from datetime import datetime, timezone
from base import Base
from sqlalchemy import ForeignKey
from typing import TYPE_CHECKING

if TYPE_CHECKING:
      from user.models.guest_message_model import GuestMessageModel
      from user.models.user_account_model import UserModel

class GuestMessageReplyModel(Base):
      __tablename__="guest_message_replies"
      
      id: Mapped[int] = mapped_column(
            pg.INTEGER, 
            primary_key=True,
            index=True,
            autoincrement=True,
            nullable=True
      )
      public_id: Mapped[UUID] = mapped_column(
            pg.UUID,
            nullable=False,
            default=uuid4
      )
      reply_by_id: Mapped[int] = mapped_column(
            pg.INTEGER,
            ForeignKey("user_accounts.id", ondelete="CASCADE"),
            nullable=False,
            index=True
      )
      guest_message_id: Mapped[int] = mapped_column(
            pg.INTEGER,
            ForeignKey("guest_messages.id", ondelete="CASCADE"),
            nullable=False
      )
      
      reply: Mapped[str] = mapped_column(pg.TEXT, nullable=False)
      created_at: Mapped[datetime] = mapped_column(
            pg.TIMESTAMP(timezone=True), 
            nullable=False,
            default=lambda:datetime.now(timezone.utc)
            )
      
      #Relationships
      guest_message: Mapped["GuestMessageModel"] = relationship(
            back_populates="guest_message_reply",
            foreign_keys=[guest_message_id]
      )
      
      replier: Mapped["UserModel"] = relationship(
            foreign_keys=[reply_by_id], 
            back_populates="guest_messages"
            )
      
      