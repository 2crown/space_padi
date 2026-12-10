import asyncio
from types import SimpleNamespace
from typing import cast

import pytest
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import configure_mappers

from user.models.additional_preferences_model import (
    AgeRangeOfPreferredCoRenter,
    PrefreferredGenderOfCorenters,
    UserAdditionalPreferencesModel,
    UtilitySharingPreferences,
)
from user.models.user_account_model import UserModel
from user.models.user_lifestyle_prefrences_model import (
    Cleanliness,
    NoiseTolerance,
    PetOwnershipPrefrence,
    SmokingHabits,
    UserLifestylePreferencesModel,
    WorkFromHomeFrequency,
)
from user.controller.user_controller import UserController
from user.schemas.user_lifestyle_preferences import CreateLifestylePreferencesSchema


@pytest.fixture(autouse=True)
def configure_application_mappers(monkeypatch):
    monkeypatch.setenv("NEXT_AUTH_SECRET", "test-nextauth-secret")
    monkeypatch.setenv("NEXTAUTH_URL", "http://localhost:3000")
    import main  # noqa: F401

    configure_mappers()


class FakeResult:
    def __init__(self, value):
        self.value = value

    def scalars(self):
        return self

    def first(self):
        return self.value


class FakeSession:
    def __init__(self, existing_values):
        self.existing_values = iter(existing_values)
        self.added = []
        self.commit_count = 0

    async def execute(self, statement):
        return FakeResult(next(self.existing_values))

    def add(self, value):
        self.added.append(value)

    async def commit(self):
        self.commit_count += 1


def lifestyle_data():
    return CreateLifestylePreferencesSchema(
        cooking_habit="rarely cook",
        smoking_habit="non-smoker",
        pet_ownership="have pets",
        typical_sleep_schedule="early riser",
        cleanliness_level="messy",
        guest_policy="no guests",
        noise_tolerance="noisy environment",
        work_from_home_frequency="ocassionally",
        study_from_home_frequency="never",
        work_schedule="remote",
        age_range_of_preferred_co_renters="18-25",
        utility_sharing_preferences="split equally",
        preferred_gender_of_co_renters="no preference",
        shared_space_expectations="Rotate shared chores",
    )


def test_store_creates_lifestyle_and_additional_preferences():
    data = lifestyle_data()
    session = FakeSession([None, None])

    result = asyncio.run(
        UserController().storeUserLifestylePreference(
            lifestyle_data=data,
            current_user=cast(UserModel, SimpleNamespace(id=42)),
            session=cast(AsyncSession, session),
        )
    )

    assert result is data
    assert jsonable_encoder(result)["cooking_habit"] == "rarely cook"
    assert session.commit_count == 1
    assert len(session.added) == 2
    lifestyle, additional = session.added
    assert isinstance(lifestyle, UserLifestylePreferencesModel)
    assert lifestyle.user_account_id == 42
    assert lifestyle.smoking_habits is SmokingHabits.non_smoking
    assert lifestyle.pet_ownership is PetOwnershipPrefrence.have_pet
    assert lifestyle.cleanliness is Cleanliness.very_messy
    assert lifestyle.noise_tolerance is NoiseTolerance.very_noisy
    assert lifestyle.work_from_home_frequency is WorkFromHomeFrequency.occasionally
    assert isinstance(additional, UserAdditionalPreferencesModel)
    assert additional.user_account_id == 42
    assert additional.shared_space_expectations == "Rotate shared chores"
    assert (
        additional.age_range_of_preferred_co_renters
        is AgeRangeOfPreferredCoRenter.range_18_25
    )
    assert (
        additional.utility_sharing_preferences
        is UtilitySharingPreferences.split_equally
    )
    assert (
        additional.preferred_gender_of_co_renters
        is PrefreferredGenderOfCorenters.no_preference
    )


def test_store_updates_existing_lifestyle_and_additional_preferences():
    data = lifestyle_data()
    existing_lifestyle = SimpleNamespace(user_account_id=42)
    existing_additional = SimpleNamespace(user_account_id=42)
    session = FakeSession([existing_lifestyle, existing_additional])

    result = asyncio.run(
        UserController().storeUserLifestylePreference(
            lifestyle_data=data,
            current_user=cast(UserModel, SimpleNamespace(id=42)),
            session=cast(AsyncSession, session),
        )
    )

    assert result is data
    assert session.commit_count == 1
    assert session.added == []
    assert existing_lifestyle.smoking_habits is SmokingHabits.non_smoking
    assert existing_lifestyle.cleanliness is Cleanliness.very_messy
    assert (
        existing_additional.age_range_of_preferred_co_renters
        is AgeRangeOfPreferredCoRenter.range_18_25
    )
