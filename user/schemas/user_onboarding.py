from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from user.models.additional_preferences_model import (
    AgeRangeOfPreferredCoRenter,
    PrefreferredGenderOfCorenters,
    UtilitySharingPreferences,
)
from user.models.living_preferences_model import (
    FurnishedState,
    PreferredRentPaymentIntervals,
)
from user.models.social_and_personal_preferences_model import (
    EnglishLanguageLevel,
    ReligiousPreference,
)
from user.models.user_financial_information_model import (
    AnnualRentBudgetRange,
    EmploymentStatus,
)
from user.models.user_lifestyle_prefrences_model import WorkSchedule

class PersonalAddressStep(BaseModel):
    telephone: str = Field(min_length=1, max_length=50)
    DOB: date
    street: str = Field(min_length=1, max_length=225)
    city: str = Field(min_length=1, max_length=225)
    lga_id: int = Field(gt=0)
    is_primary: bool = True


class LifestyleAdditionalStep(BaseModel):
    cooking_habit: Literal[
        "rarely cook", "occasionally cook", "cook regularly"
    ] | None = None
    smoking_habit: Literal[
        "non-smoker", "occasional smoker", "regular smoker"
    ]
    pet_ownership: Literal[
        "no pets", "have pets", "prefer no pets", "open to pets"
    ]
    typical_sleep_schedule: Literal["early riser", "night owl", "flexible"]
    cleanliness_level: Literal[
        "very messy", "messy", "average", "clean", "very clean"
    ]
    guest_policy: Literal[
        "no guests", "occasional guests", "frequent guests"
    ]
    noise_tolerance: Literal["very quiet", "moderate noise", "noisy environment"]
    work_from_home_frequency: Literal[
        "never", "occasionally", "ocassionally", "occassionally", "frequently", "always"
    ] | None = None
    study_from_home_frequency: Literal[
        "never", "occasionally", "ocassionally", "occassionally", "frequently", "always"
    ] | None = None
    work_schedule: WorkSchedule | None = None
    age_range_of_preferred_co_renters: AgeRangeOfPreferredCoRenter
    utility_sharing_preferences: UtilitySharingPreferences
    preferred_gender_of_co_renters: PrefreferredGenderOfCorenters
    shared_space_expectations: str | None = None


class LivingPreferencesStep(BaseModel):
    preferred_location_or_neighbourhood: str | None = Field(
        default=None, max_length=225
    )
    preferred_rent_payment_interval: PreferredRentPaymentIntervals
    required_furnished_state: FurnishedState
    preferred_number_of_co_renters: int = Field(ge=0)
    required_shared_bathroom: bool = False
    required_parking_lots: bool = False


class SocialPreferencesStep(BaseModel):
    english_language_level: EnglishLanguageLevel | None = None
    indigenous_language_spoken: str | None = Field(default=None, max_length=225)
    can_speak_nigerian_pidgin_english: bool = False
    hobbies: str = Field(max_length=225)
    social_media_profile_link: str = Field(max_length=225)
    religious_preference: ReligiousPreference | None = None
    ethnic_group_preference: str = Field(max_length=225)


class FinancialInformationStep(BaseModel):
    employment_status: EmploymentStatus
    annual_rent_budget_range: AnnualRentBudgetRange


class StudentDetailsStep(BaseModel):
    institution_name: str = Field(min_length=1, max_length=225)
    course_of_study: str | None = Field(default=None, max_length=225)
    year_of_study: str = Field(min_length=1, max_length=225)


class OnboardingStateResponse(BaseModel):
    public_id: UUID
    current_step: str
    available_steps: list[str]
    required_steps: list[str]
    completed_steps: list[str]
    is_complete: bool
    can_submit: bool
    created_at: datetime
    updated_at: datetime


class OnboardingStepResponse(BaseModel):
    step: str
    data: dict[str, object] | None


class OnboardingSubmissionResponse(BaseModel):
    message: Literal["Onboarding completed"]
    is_complete: Literal[True]
    completed_at: datetime
