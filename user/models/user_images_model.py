from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
import sqlalchemy.dialects.postgresql as pg
from typing import TYPE_CHECKING
from uuid import UUID, uuid4
from datetime import datetime, timezone
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel
    from user.models.user_verification_documents import UserVrificatioDocumentModel

class UserImageUrlModel(Base):
    __tablename__ = "user_image_urls"

    id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, autoincrement=True)
    public_id: Mapped[UUID] = mapped_column(
            pg.UUID,
            index=True,
            nullable=False,
            unique=True,
            default=uuid4
        )
    
    user_image_url: Mapped[str] = mapped_column(pg.VARCHAR(225), nullable=False)
    created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc))
    
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False
    )
    user_account: Mapped["UserModel"] = relationship(back_populates="images")
    
    document_verification_documents: Mapped[
        list["UserVrificatioDocumentModel"]
    ] = relationship(
        back_populates="document_image",
        foreign_keys="UserVrificatioDocumentModel.document_image_id",
    )
    passport_verification_documents: Mapped[
        list["UserVrificatioDocumentModel"]
    ] = relationship(
        back_populates="passport_photograph",
        foreign_keys="UserVrificatioDocumentModel.user_passport_photograph_id",
    )


