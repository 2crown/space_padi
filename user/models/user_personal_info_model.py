from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
import sqlalchemy.dialects.postgresql as pg
from typing import TYPE_CHECKING
from uuid import uuid4, UUID
from datetime import datetime, date, timezone
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel

class UserPersonalInfoModel(Base):
    __tablename__ = "user_personal_infos"


    id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, autoincrement=True)
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID,
        index=True,
        nullable=False,
            unique=True,
            default=uuid4
        )  
    
    telephone: Mapped[str] = mapped_column(pg.VARCHAR(50), nullable=False, unique=True)
    DOB: Mapped[date] = mapped_column(pg.DATE, nullable=False)
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
        unique=True,
    )
    
    created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    user_account: Mapped["UserModel"] = relationship(back_populates="personal_info", foreign_keys=[user_account_id])


