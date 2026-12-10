from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from typing import TYPE_CHECKING
import sqlalchemy.dialects.postgresql as pg
from uuid import UUID, uuid4
from datetime import datetime, timezone
from enum import Enum
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel


class ReferenceRelationship(str, Enum):
    parent = 'parent'
    sibling = 'sibling'
    friend = 'friend'
    colleague = 'colleague'
    no_preference = 'no preference'

class RefrenceCount(int, Enum):
    first_reference = 1
    second_reference = 2

class UtilitySharingPreferences(str, Enum):
    split_equally = 'split equally'
    based_on_usage = 'based on usage'
    included_in_rent = 'included in rent'


class UserReferencesModel(Base):
    __tablename__ = "user_references"
  
    id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, autoincrement=True)
    public_id: Mapped[UUID] = mapped_column(
            pg.UUID,
            index=True,
            nullable=False, 
            unique=True,
            default=uuid4
        )  
    

    first_name: Mapped[str] = mapped_column('first_name', pg.VARCHAR(225), nullable=False)
    last_name: Mapped[str] = mapped_column('last_name', pg.VARCHAR(225), nullable=False)
    email: Mapped[str] = mapped_column('email', pg.VARCHAR(225), nullable=False)
    telephone: Mapped[str] = mapped_column('telephone', pg.VARCHAR(225), nullable=False)
    reference_relationship: Mapped[str] = mapped_column('reference_relationship', pg.ENUM(ReferenceRelationship), nullable=False)
    reference_count: Mapped[int] = mapped_column('reference_count', pg.ENUM(RefrenceCount), nullable=False)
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
    user_account: Mapped["UserModel"] = relationship(back_populates="references", foreign_keys=[user_account_id])
    

    