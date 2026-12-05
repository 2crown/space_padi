from sqlalchemy.orm import Mapped, mapped_column, relationship
from enum import Enum
from sqlalchemy import ForeignKey
from typing import TYPE_CHECKING
import sqlalchemy.dialects.postgresql as pg
from uuid import UUID, uuid4
from datetime import datetime, timezone
from base import Base

if TYPE_CHECKING:
    from user.models.user_account_model import UserModel


class AnnualRentBudgetRange(str, Enum):
    below_100k = 'below 100k'
    between_100k_200k = 'between 100k - 200k'
    between_200k_300k = 'between 200k - 300k'
    between_300k_400k = 'between 300k - 400k'
    between_400k_500k = 'between 400k - 500k'
    above_100k = 'above 500k'

class EmploymentStatus(str, Enum):
    student = 'student'
    professional = 'professional'
    business_owner = 'business owner'
    civil_servant = 'civil servant'
    unemployed = 'unemployed'
    other = 'others'


class UserFinancialInformationModel(Base):
    __tablename__ = "user_financial_informations"
  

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
    
    
    employment_status: Mapped[str] = mapped_column(pg.ENUM(EmploymentStatus), nullable=False)
    annual_rent_budget_range: Mapped[str] = mapped_column(pg.ENUM(AnnualRentBudgetRange), nullable=False)
    created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc))

    # Foreign key column
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
        unique=True,
    )
    user_account: Mapped["UserModel"] = relationship(
        back_populates="financial_information", foreign_keys=[user_account_id]
    )
    

