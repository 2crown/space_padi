from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship
from base import Base

if TYPE_CHECKING:
    from post.models.post_model import PostModel


class PostTypesModel(Base):
    __tablename__ = "post_types"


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
    post_type: Mapped[str] = mapped_column(
        "post_type", pg.VARCHAR(225), nullable=False, unique=True
    )
    post_type_description: Mapped[str] = mapped_column(
        "description", pg.TEXT, nullable=True
    )
    code: Mapped[str] = mapped_column(
        "code", pg.VARCHAR(225), nullable=False, unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default=datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )
    
    #Relationship
    posts: Mapped[list["PostModel"]] = relationship(back_populates="post_type")
