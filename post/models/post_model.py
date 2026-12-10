from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import Computed, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.post_address import PostAddressModel
    from post.models.post_comment_model import PostCommentModel
    from post.models.post_image_model import PostImageUrlModel
    from post.models.post_type_model import PostTypesModel
    from user.models.user_account_model import UserModel


class PostModel(Base):
    __tablename__ = "posts"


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
   

    description: Mapped[str] = mapped_column(
        "description", pg.VARCHAR(225), nullable=False
    )
    max_co_renter: Mapped[int] = mapped_column(
        "max_co_renter", pg.NUMERIC, nullable=False, default =1
    )
    rent: Mapped[int] = mapped_column("rent", pg.BIGINT, nullable=False)
    caution_fee: Mapped[int] = mapped_column(
        "caution_fee", pg.BIGINT, nullable=True
    )
    agent_fee: Mapped[int] = mapped_column("agent_fee", pg.BIGINT, nullable=True)
    total_fee: Mapped[int] = mapped_column(
        pg.BIGINT,
        Computed(
            "rent + COALESCE(caution_fee, 0) + COALESCE(agent_fee, 0)",
            persisted=True,
        ),
    )
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )
    post_maker_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
        index=True
    )
    post_type_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("post_types.id"),
        nullable=False,
    )
    
    #Relationships 
    post_maker: Mapped["UserModel"] = relationship(back_populates="posts", foreign_keys=[post_maker_id])
    post_type: Mapped["PostTypesModel"] = relationship(back_populates="posts", foreign_keys=[post_type_id])
    images: Mapped[list["PostImageUrlModel"]] = relationship(
        back_populates="post", foreign_keys="PostImageUrlModel.post_id"
    )
    comments: Mapped[list["PostCommentModel"]] = relationship(
        back_populates="post", foreign_keys="PostCommentModel.post_id"
    )
    address: Mapped[Optional["PostAddressModel"]] = relationship(
        back_populates="post", foreign_keys="PostAddressModel.post_id"
    )
