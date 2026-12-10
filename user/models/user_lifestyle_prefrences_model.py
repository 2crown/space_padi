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


class CookingHabits(str, Enum):
    rarely_cook = 'rarely cook'
    occasionally_cook = 'occasionally cook'
    cook_regularly = 'cook regularly'

class SmokingHabits(str, Enum):
    non_smoking = 'non-smoking'
    occasional_smoker = 'occasional smoker'
    regular_smoker = 'regular smoker'

class PetOwnershipPrefrence(str, Enum):
    no_pets = 'no pets'
    have_pet = 'have pet'
    prefer_pets = 'prefer pets'
    prefer_no_pets = 'prefer no pets'
    open_to_pets = 'open to pets'

class TypicalSleepSchedule(str, Enum):
    early_riser = 'early rise'
    night_owl = 'night owl'
    flexible = 'flexible'

class Cleanliness(str, Enum):
    very_messy = 'very messy'
    average = 'average'
    very_clean = 'very clean'


class GuestPolicy(str, Enum):
    no_guests = 'no guests'
    occasional_guests = 'occasional guests'
    frequent_guests = 'frequent guests'


class NoiseTolerance(str, Enum):
    very_quiet = 'very_quiet'
    moderate_noise = 'moderate_noise'
    very_noisy = 'very noisy'

class WorkFromHomeFrequency(str, Enum):
    never = 'never'
    occasionally = 'occasionally'
    frequently = 'frequently'
    always = 'always'

class StudyFromHomeFrequency(str, Enum):
    never = 'never'
    occasionally = 'occasionally'
    frequently = 'frequently'
    always = 'always'

class WorkSchedule(str, Enum):
    remote = 'remote'
    hybrid = 'hybrid'
    office = 'office'



class UserLifestylePreferencesModel(Base):
    __tablename__ = "user_lifestyle_preferences"
  

    id: Mapped[int] = mapped_column(pg.INTEGER, primary_key=True, index=True, autoincrement=True)
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID,
        index=True,
        nullable=False, 
            unique=True,
            default=uuid4
        )  
    

    cooking_habits: Mapped[str] = mapped_column(pg.ENUM(CookingHabits), nullable=True)
    smoking_habits: Mapped[str] = mapped_column(pg.ENUM(SmokingHabits), nullable=False)
    pet_ownership: Mapped[str] = mapped_column(pg.ENUM(PetOwnershipPrefrence), nullable=False)
    typical_sleep_schedule: Mapped[str] = mapped_column(pg.ENUM(TypicalSleepSchedule), nullable=False)
    cleanliness: Mapped[str] = mapped_column(pg.ENUM(Cleanliness), nullable=False)
    guest_policy: Mapped[str] = mapped_column(pg.ENUM(GuestPolicy), nullable=False)
    noise_tolerance: Mapped[str] = mapped_column(pg.ENUM(NoiseTolerance), nullable=False)
    work_from_home_frequency: Mapped[str] = mapped_column(pg.ENUM(WorkFromHomeFrequency), nullable=True)
    study_from_home_frequency: Mapped[str] = mapped_column(pg.ENUM(StudyFromHomeFrequency), nullable=True)
    work_schedule: Mapped[str] = mapped_column(pg.ENUM(WorkSchedule), nullable=True)
    created_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Foreign key column
    user_account_id: Mapped[int] = mapped_column(
        pg.INTEGER,
        ForeignKey("user_accounts.id"),
        nullable=False,
        unique=True,
    )
    
    user_account: Mapped["UserModel"] = relationship(
        back_populates="lifestyle_preference", foreign_keys=[user_account_id]
    )

        
    

    