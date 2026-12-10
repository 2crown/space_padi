from enum import Enum

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from user.models.additional_preferences_model import (
    AgeRangeOfPreferredCoRenter,
    PrefreferredGenderOfCorenters,
    UserAdditionalPreferencesModel,
    UtilitySharingPreferences,
)
from user.models.user_account_model import UserModel
from user.models.user_lifestyle_prefrences_model import (
    Cleanliness,
    CookingHabits,
    GuestPolicy,
    NoiseTolerance,
    PetOwnershipPrefrence,
    SmokingHabits,
    StudyFromHomeFrequency,
    TypicalSleepSchedule,
    UserLifestylePreferencesModel,
    WorkFromHomeFrequency,
    WorkSchedule,
)
from user.schemas.user_lifestyle_preferences import CreateLifestylePreferencesSchema


def _enum_value(
    enum_type: type[Enum],
    value: str,
    aliases: dict[str, str] | None = None,
) -> Enum:
    return enum_type((aliases or {}).get(value, value))


async def storeUserLifestylePreference(
    lifestyle_data: CreateLifestylePreferencesSchema,
    current_user: UserModel,
    session: AsyncSession,
    commit: bool = True,
) -> CreateLifestylePreferencesSchema:
    lifestyle_values = {
        "cooking_habits": _enum_value(CookingHabits, lifestyle_data.cooking_habit),
        "smoking_habits": _enum_value(
            SmokingHabits,
            lifestyle_data.smoking_habit,
            {"non-smoker": "non-smoking"},
        ),
        "pet_ownership": _enum_value(
            PetOwnershipPrefrence,
            lifestyle_data.pet_ownership,
            {"have pets": "have pet"},
        ),
        "typical_sleep_schedule": _enum_value(
            TypicalSleepSchedule,
            lifestyle_data.typical_sleep_schedule,
            {"early riser": "early rise"},
        ),
        "cleanliness": _enum_value(
            Cleanliness,
            lifestyle_data.cleanliness_level,
            {"messy": "very messy", "clean": "very clean"},
        ),
        "guest_policy": _enum_value(GuestPolicy, lifestyle_data.guest_policy),
        "noise_tolerance": _enum_value(
            NoiseTolerance,
            lifestyle_data.noise_tolerance,
            {
                "very quiet": "very_quiet",
                "moderate noise": "moderate_noise",
                "noisy environment": "very noisy",
            },
        ),
        "work_from_home_frequency": _enum_value(
            WorkFromHomeFrequency,
            lifestyle_data.work_from_home_frequency,
            {"occassionally": "occasionally", "ocassionally": "occasionally"},
        ),
        "study_from_home_frequency": _enum_value(
            StudyFromHomeFrequency,
            lifestyle_data.study_from_home_frequency,
            {"occassionally": "occasionally", "ocassionally": "occasionally"},
        ),
        "work_schedule": _enum_value(WorkSchedule, lifestyle_data.work_schedule),
        
    }
    additional_values = {
        "age_range_of_preferred_co_renters": _enum_value(
            AgeRangeOfPreferredCoRenter,
            lifestyle_data.age_range_of_preferred_co_renters,
        ),
        "utility_sharing_preferences": _enum_value(
            UtilitySharingPreferences,
            lifestyle_data.utility_sharing_preferences,
        ),
        "preferred_gender_of_co_renters": _enum_value(
            PrefreferredGenderOfCorenters,
            lifestyle_data.preferred_gender_of_co_renters,
        ),
        
        "shared_space_expectations": lifestyle_data.shared_space_expectations,
    }

    lifestyle_result = await session.execute(
        select(UserLifestylePreferencesModel).where(
            UserLifestylePreferencesModel.user_account_id == current_user.id
        )
    )
    existing_lifestyle = lifestyle_result.scalars().first()
    if existing_lifestyle is None:
        session.add(
            UserLifestylePreferencesModel(
                **lifestyle_values,
                user_account_id=current_user.id,
            )
        )
    else:
        for key, value in lifestyle_values.items():
            setattr(existing_lifestyle, key, value)

    additional_result = await session.execute(
        select(UserAdditionalPreferencesModel).where(
            UserAdditionalPreferencesModel.user_account_id == current_user.id
        )
    )
    existing_additional = additional_result.scalars().first()
    if existing_additional is None:
        session.add(
            UserAdditionalPreferencesModel(
                **additional_values,
                user_account_id=current_user.id,
            )
        )
    else:
        for key, value in additional_values.items():
            setattr(existing_additional, key, value)

    if commit:
        await session.commit()
    return lifestyle_data
