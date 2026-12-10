from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship
from base import Base

if TYPE_CHECKING:
    from post.models.post_model import PostModel


class PostImageUrlModel(Base):
    __tablename__ = "post_image_urls"
 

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
    image_url: Mapped[str] = mapped_column(
        "image_url", pg.VARCHAR(225), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc)
    )
    post_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("posts.id"),
        nullable=False,
    )
    
    #Relationship
    post: Mapped["PostModel"] = relationship(back_populates="images")


