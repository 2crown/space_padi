from typing import TYPE_CHECKING

from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base
import sqlalchemy.dialects.postgresql as pg
from datetime import datetime, timezone


if TYPE_CHECKING:
    from user.models.user_account_model import UserModel

role_users = Table(
    "role_users",
    Base.metadata,
    
    Column(
        "user_account_id",
        pg.INTEGER,
        ForeignKey("user_accounts.id", ondelete="CASCADE"),
        primary_key=True,
        index=True
    ),
    Column(
        "role_id",
        pg.INTEGER,
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True,
        index=True
    ),
)


class RoleModel(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column(pg.VARCHAR(100), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    created_by_id: Mapped[int] = mapped_column(pg.INTEGER, ForeignKey("user_accounts.id"), nullable=True)     
    
    
    users: Mapped[list["UserModel"]] = relationship(
        secondary=role_users,
        back_populates="roles"
    )
