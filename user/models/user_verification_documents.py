from sqlalchemy import ForeignKey

from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
import sqlalchemy.dialects.postgresql as pg
from uuid import UUID, uuid4
from datetime import datetime, timezone
from enum import Enum
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel
    from user.models.user_images_model import UserImageUrlModel

class DocumentType(str, Enum):
    voters_card = 'voter card'
    national_identification_number= 'national identificaton number'
    divers_licence = 'driver licence'
    national_passport = 'national passport'
    international_passport = 'international passport'





class UserVrificatioDocumentModel(Base):
    __tablename__ = "user_verification_documents"
    id: Mapped[int] = mapped_column(primary_key=True,nullable=False, autoincrement=True, index=True)
    public_id: Mapped[UUID] = mapped_column(
            pg.UUID,
            index=True,
            nullable=False, 
            unique=True,
            default=uuid4
        )  
    

    document_type: Mapped[str] = mapped_column(pg.ENUM(DocumentType), nullable=True, index=True)
    national_identification_number: Mapped[int] = mapped_column('national_identification_number', pg.VARCHAR(), nullable=False)
    document_number: Mapped[int] = mapped_column('document_number', pg.NUMERIC, nullable=False)
    background_check_consent: Mapped[bool] = mapped_column('background_check_consent', pg.BOOLEAN, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
            "created_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
        )
    updated_at: Mapped[datetime] = mapped_column(
            "updated_at", pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
        )
    # Foreign key column
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False
    )

    document_image_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_image_urls.id"),
        nullable=False,
        index=True
    )
    user_passport_photograph_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_image_urls.id"),
        nullable=False,
        index=True
    )
    user_account: Mapped["UserModel"] = relationship(
        back_populates="verification_documents"
    )
    document_image: Mapped["UserImageUrlModel"] = relationship(
        back_populates="document_verification_documents",
        foreign_keys=[document_image_id],
    )
    passport_photograph: Mapped["UserImageUrlModel"] = relationship(
        back_populates="passport_verification_documents",
        foreign_keys=[user_passport_photograph_id],
    )
    