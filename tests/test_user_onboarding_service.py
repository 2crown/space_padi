import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from typing import cast
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import configure_mappers

from user.models.user_account_model import UserModel
from user.models.user_address_model import UserAddressModel
from user.models.user_financial_information_model import (
    EmploymentStatus,
)
from user.models.user_onboarding_model import UserOnboardingStateModel
from user.models.user_personal_info_model import UserPersonalInfoModel
from user.services.user_onboarding_service import (
    get_onboarding_step_data,
    previous_onboarding_step,
    save_onboarding_step,
    start_onboarding_edit,
    submit_onboarding,
)


@pytest.fixture(autouse=True)
def configure_application_mappers(monkeypatch):
    monkeypatch.setenv("NEXT_AUTH_SECRET", "test-nextauth-secret")
    monkeypatch.setenv("NEXTAUTH_URL", "http://localhost:3000")
    import main  # noqa: F401

    configure_mappers()


class FakeResult:
    def __init__(self, value=None):
        self.value = value

    def scalar_one_or_none(self):
        return self.value

    def scalars(self):
        return self

    def first(self):
        return self.value


class FakeSession:
    def __init__(self, values=None):
        self.values = iter(values or [])
        self.added = []
        self.commit_count = 0
        self.rollback_count = 0

    async def execute(self, statement):
        return FakeResult(next(self.values, None))

    def add(self, value):
        self.added.append(value)

    async def commit(self):
        self.commit_count += 1
        now = datetime.now(timezone.utc)
        for value in self.added:
            if isinstance(value, UserOnboardingStateModel):
                value.public_id = value.public_id or uuid4()
                value.created_at = now
                value.updated_at = now

    async def rollback(self):
        self.rollback_count += 1


def test_saving_personal_address_creates_records_and_advances():
    session = FakeSession()
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        save_onboarding_step(
            "personal_address",
            {
                "telephone": "+2348012345678",
                "DOB": "1995-03-14",
                "street": "10 Example Street",
                "city": "Lagos",
                "lga_id": 1,
            },
            cast(AsyncSession, session),
            user,
        )
    )

    assert result["current_step"] == "lifestyle_additional"
    assert result["completed_steps"] == ["personal_address"]
    assert session.commit_count == 1
    assert sum(isinstance(item, UserPersonalInfoModel) for item in session.added) == 1
    assert sum(isinstance(item, UserAddressModel) for item in session.added) == 1


def test_reading_personal_address_includes_saved_lga_state():
    personal = SimpleNamespace(telephone="+2348012345678", DOB="1995-03-14")
    address = SimpleNamespace(
        street="10 Example Street",
        city="Lagos",
        lga_id=17,
        is_primary=True,
    )
    session = FakeSession([personal, address, 6])
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        get_onboarding_step_data(
            "personal_address",
            cast(AsyncSession, session),
            user,
        )
    )

    assert result is not None
    assert result["state_id"] == 6
    assert result["lga_id"] == 17


def test_saving_later_stage_before_current_is_rejected():
    session = FakeSession(
        [UserOnboardingStateModel(
            user_account_id=42,
            public_id=uuid4(),
            current_step="personal_address",
            completed_steps=[],
            is_complete=False,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )]
    )
    user = cast(UserModel, SimpleNamespace(id=42))

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            save_onboarding_step(
                "living_preferences",
                {
                    "preferred_rent_payment_interval": "monthly",
                    "required_furnished_state": "furnished",
                    "preferred_number_of_co_renters": 1,
                },
                cast(AsyncSession, session),
                user,
            )
        )

    assert error.value.status_code == 409
    assert session.commit_count == 0


def test_previous_moves_back_without_removing_completed_data():
    state = UserOnboardingStateModel(
        user_account_id=42,
        public_id=uuid4(),
        current_step="lifestyle_additional",
        completed_steps=["personal_address"],
        is_complete=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    session = FakeSession([state, None])
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        previous_onboarding_step(cast(AsyncSession, session), user)
    )

    assert result["current_step"] == "personal_address"
    assert result["completed_steps"] == ["personal_address"]


def test_starting_edit_reopens_onboarding_without_removing_saved_stages():
    completed_at = datetime.now(timezone.utc)
    state = UserOnboardingStateModel(
        user_account_id=42,
        public_id=uuid4(),
        current_step="completed",
        completed_steps=["personal_address", "lifestyle_additional"],
        is_complete=True,
        completed_at=completed_at,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    session = FakeSession([state, None])
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        start_onboarding_edit(cast(AsyncSession, session), user)
    )

    assert result["current_step"] == "personal_address"
    assert result["completed_steps"] == [
        "personal_address",
        "lifestyle_additional",
    ]
    assert result["is_complete"] is False
    assert state.completed_at is None
    assert session.commit_count == 1


def test_saving_stage_after_reopening_updates_existing_profile_data():
    state = UserOnboardingStateModel(
        user_account_id=42,
        public_id=uuid4(),
        current_step="completed",
        completed_steps=["personal_address", "lifestyle_additional"],
        is_complete=True,
        completed_at=datetime.now(timezone.utc),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    personal = SimpleNamespace(telephone="+2348000000000", DOB="1995-03-14")
    address = SimpleNamespace(
        street="Old Street",
        city="Old City",
        lga_id=1,
        is_primary=True,
    )
    session = FakeSession([state, None, state, personal, address, None])
    user = cast(UserModel, SimpleNamespace(id=42))
    async_session = cast(AsyncSession, session)

    asyncio.run(start_onboarding_edit(async_session, user))
    result = asyncio.run(
        save_onboarding_step(
            "personal_address",
            {
                "telephone": "+2348012345678",
                "DOB": "1995-03-14",
                "street": "10 Example Street",
                "city": "Lagos",
                "lga_id": 1,
            },
            async_session,
            user,
        )
    )

    assert personal.telephone == "+2348012345678"
    assert address.street == "10 Example Street"
    assert address.city == "Lagos"
    assert state.is_complete is False
    assert result["current_step"] == "lifestyle_additional"
    assert session.commit_count == 2


def test_submit_requires_all_steps():
    state = UserOnboardingStateModel(
        user_account_id=42,
        public_id=uuid4(),
        current_step="lifestyle_additional",
        completed_steps=["personal_address"],
        is_complete=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    session = FakeSession([state, None])
    user = cast(UserModel, SimpleNamespace(id=42))

    with pytest.raises(HTTPException) as error:
        asyncio.run(submit_onboarding(cast(AsyncSession, session), user))

    assert error.value.status_code == 409
    detail = cast(dict[str, object], error.value.detail)
    assert detail["missing_steps"] == [
        "lifestyle_additional",
        "living_preferences",
        "social_preferences",
        "financial_information",
    ]
    assert session.commit_count == 0


def test_student_status_adds_student_stage_after_financial_step():
    state = UserOnboardingStateModel(
        user_account_id=42,
        public_id=uuid4(),
        current_step="ready_to_submit",
        completed_steps=[
            "personal_address",
            "lifestyle_additional",
            "living_preferences",
            "social_preferences",
            "financial_information",
        ],
        is_complete=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    existing_financial = SimpleNamespace(
        employment_status=EmploymentStatus.professional,
        annual_rent_budget_range="below 100k",
    )
    session = FakeSession([state, existing_financial, existing_financial])
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        save_onboarding_step(
            "financial_information",
            {
                "employment_status": "student",
                "annual_rent_budget_range": "below 100k",
            },
            cast(AsyncSession, session),
            user,
        )
    )

    assert result["current_step"] == "student_details"
    assert "student_details" in result["required_steps"]


def test_lifestyle_step_saves_both_preference_tables_in_one_commit():
    state = SimpleNamespace(
        current_step="lifestyle_additional",
        completed_steps=["personal_address"],
        is_complete=False,
        public_id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    session = FakeSession([state, None, None, None, None])
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        save_onboarding_step(
            "lifestyle_additional",
            {
                "cooking_habit": "rarely cook",
                "smoking_habit": "non-smoker",
                "pet_ownership": "have pets",
                "typical_sleep_schedule": "early riser",
                "cleanliness_level": "messy",
                "guest_policy": "no guests",
                "noise_tolerance": "noisy environment",
                "work_from_home_frequency": "ocassionally",
                "study_from_home_frequency": "never",
                "work_schedule": "remote",
                "age_range_of_preferred_co_renters": "18-25",
                "utility_sharing_preferences": "split equally",
                "preferred_gender_of_co_renters": "no preference",
                "shared_space_expectations": "Rotate shared chores",
            },
            cast(AsyncSession, session),
            user,
        )
    )

    assert result["current_step"] == "living_preferences"
    assert result["completed_steps"] == [
        "personal_address",
        "lifestyle_additional",
    ]
    assert session.commit_count == 1
    assert len(session.added) == 2
