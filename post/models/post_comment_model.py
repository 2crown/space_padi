from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from post.models.post_model import PostModel
    from user.models.user_account_model import UserModel


class PostCommentModel(Base):
    __tablename__ = "post_comments"
  

    id: Mapped[int] = mapped_column(
        pg.INTEGER,
        primary_key=True,
        index=True,
        nullable=False,
        autoincrement=True,
    )
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID,
        index=True,
        nullable=False,
        unique=True,
        default=uuid4,
    )
    comment: Mapped[str] = mapped_column("comment", pg.TEXT(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=datetime.utcnow
    )
    post_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("posts.id"),
        nullable=False,
    )
    post_maker_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
    )
    comment_maker_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
    )
    
    #Relationship
    post: Mapped["PostModel"] = relationship(back_populates="comments")
    post_maker: Mapped["UserModel"] = relationship(
        back_populates="post_comments",
        foreign_keys=[post_maker_id],
    )
    comment_maker: Mapped["UserModel"] = relationship(
        back_populates="comments",
        foreign_keys=[comment_maker_id],
    )

