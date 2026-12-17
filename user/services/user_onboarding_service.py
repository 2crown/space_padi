from datetime import datetime, timezone
from enum import Enum
from typing import Any

from fastapi import HTTPException, status
from pydantic import BaseModel, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from address.models.local_government_model import LGAModel
from user.models.additional_preferences_model import UserAdditionalPreferencesModel
from user.models.living_preferences_model import UserLivingPreferencesModel
from user.models.social_and_personal_preferences_model import (
    UserSocialPersonalPreferencesModel,
)
from user.models.student_user_record_model import StudentUserModel
from user.models.user_account_model import UserModel
from user.models.user_address_model import UserAddressModel
from user.models.user_financial_information_model import (
    EmploymentStatus,
    UserFinancialInformationModel,
)
from user.models.user_lifestyle_prefrences_model import (
    UserLifestylePreferencesModel,
)
from user.models.user_onboarding_model import UserOnboardingStateModel
from user.models.user_personal_info_model import UserPersonalInfoModel
from user.schemas.user_lifestyle_preferences import CreateLifestylePreferencesSchema
from user.schemas.user_onboarding import (
    FinancialInformationStep,
    LifestyleAdditionalStep,
    LivingPreferencesStep,
    PersonalAddressStep,
    SocialPreferencesStep,
    StudentDetailsStep,
)
from user.services.user_lifestyle_preference_service import (
    storeUserLifestylePreference,
)


STEP_SCHEMAS: dict[str, type[BaseModel]] = {
    "personal_address": PersonalAddressStep,
    "lifestyle_additional": LifestyleAdditionalStep,
    "living_preferences": LivingPreferencesStep,
    "social_preferences": SocialPreferencesStep,
    "financial_information": FinancialInformationStep,
    "student_details": StudentDetailsStep,
}

BASE_REQUIRED_STEPS: tuple[str, ...] = (
    "personal_address",
    "lifestyle_additional",
    "living_preferences",
    "social_preferences",
    "financial_information",
)

AVAILABLE_STEPS: tuple[str, ...] = (*BASE_REQUIRED_STEPS, "student_details")
READY_TO_SUBMIT = "ready_to_submit"


def _enum_value(value: Any) -> Any:
    return value.value if isinstance(value, Enum) else value


async def _get_financial_information(
    session: AsyncSession, user_account_id: int
) -> UserFinancialInformationModel | None:
    result = await session.execute(
        select(UserFinancialInformationModel).where(
            UserFinancialInformationModel.user_account_id == user_account_id
        )
    )
    return result.scalar_one_or_none()

 
async def _is_student(session: AsyncSession, user_account_id: int) -> bool:
    financial = await _get_financial_information(session, user_account_id)
    return (
        financial is not None
        and _enum_value(financial.employment_status) == EmploymentStatus.student.value
    )


async def _required_steps(
    session: AsyncSession, user_account_id: int
) -> list[str]:
    steps = list(BASE_REQUIRED_STEPS)
    if await _is_student(session, user_account_id):
        steps.append("student_details")
    return steps


async def _get_or_create_state(
    session: AsyncSession, user_account_id: int
) -> UserOnboardingStateModel:
    result = await session.execute(
        select(UserOnboardingStateModel).where(
            UserOnboardingStateModel.user_account_id == user_account_id
        )
    )
    state = result.scalar_one_or_none()
    if state is not None:
        return state

    state = UserOnboardingStateModel(
        user_account_id=user_account_id,
        current_step=AVAILABLE_STEPS[0],
        completed_steps=[],
    )
    session.add(state)
    return state


async def get_onboarding_state(
    session: AsyncSession, current_user: UserModel
) -> dict[str, Any]:
    state = await _get_or_create_state(session, current_user.id)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Onboarding state changed concurrently; retry the request.",
        ) from error

    required_steps = await _required_steps(session, current_user.id)
    return _state_response(state, required_steps)


async def start_onboarding_edit(
    session: AsyncSession, current_user: UserModel
) -> dict[str, Any]:
    state = await _get_or_create_state(session, current_user.id)
    if state.is_complete:
        state.is_complete = False
        state.completed_at = None
        state.current_step = AVAILABLE_STEPS[0]
        try:
            await session.commit()
        except IntegrityError as error:
            await session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Onboarding state changed concurrently; retry the request.",
            ) from error

    required_steps = await _required_steps(session, current_user.id)
    return _state_response(state, required_steps)


def _state_response(
    state: UserOnboardingStateModel, required_steps: list[str]
) -> dict[str, Any]:
    completed_steps = list(state.completed_steps or [])
    return {
        "public_id": state.public_id,
        "current_step": state.current_step,
        "available_steps": list(AVAILABLE_STEPS),
        "required_steps": required_steps,
        "completed_steps": completed_steps,
        "is_complete": state.is_complete,
        "can_submit": all(step in completed_steps for step in required_steps),
        "created_at": state.created_at,
        "updated_at": state.updated_at,
    }


async def _save_step_data(
    step_id: str,
    data: BaseModel,
    session: AsyncSession,
    current_user: UserModel,
) -> None:
    account_id = current_user.id

    if step_id == "personal_address":
        values = data.model_dump()
        result = await session.execute(
            select(UserPersonalInfoModel).where(
                UserPersonalInfoModel.user_account_id == account_id
            )
        )
        personal_info = result.scalar_one_or_none()
        if personal_info is None:
            personal_info = UserPersonalInfoModel(
                telephone=values["telephone"],
                DOB=values["DOB"],
                user_account_id=account_id,
            )
            session.add(personal_info)
        else:
            personal_info.telephone = values["telephone"]
            personal_info.DOB = values["DOB"]

        result = await session.execute(
            select(UserAddressModel).where(
                UserAddressModel.user_account_id == account_id,
                UserAddressModel.is_primary.is_(True),
            )
        )
        address = result.scalar_one_or_none()
        address_values = {
            "street": values["street"],
            "city": values["city"],
            "lga_id": values["lga_id"],
            "is_primary": values["is_primary"],
            "user_account_id": account_id,
        }
        if address is None:
            session.add(UserAddressModel(**address_values))
        else:
            for key, value in address_values.items():
                if key != "user_account_id":
                    setattr(address, key, value)
        return

    if step_id == "lifestyle_additional":
        lifestyle_data = CreateLifestylePreferencesSchema.model_validate(
            data.model_dump()
        )
        await storeUserLifestylePreference(
            lifestyle_data=lifestyle_data,
            current_user=current_user,
            session=session,
            commit=False,
        )
        return

    if step_id == "living_preferences":
        values = data.model_dump()
        result = await session.execute(
            select(UserLivingPreferencesModel).where(
                UserLivingPreferencesModel.user_account_id == account_id
            )
        )
        preferences = result.scalar_one_or_none()
        model_values = {
            "preferred_location_or_neighbourhood": values[
                "preferred_location_or_neighbourhood"
            ],
            "preferred_rent_payment_interval": values[
                "preferred_rent_payment_interval"
            ],
            "required_furnished_state": values["required_furnished_state"],
            "preferred_number_of_co_renter": values[
                "preferred_number_of_co_renters"
            ],
            "prefer_shared_bathroom": values["required_shared_bathroom"],
            "require_parking_lots": values["required_parking_lots"],
        }
        if preferences is None:
            session.add(
                UserLivingPreferencesModel(
                    **model_values,
                    user_account_id=account_id,
                )
            )
        else:
            for key, value in model_values.items():
                setattr(preferences, key, value)
        return

    if step_id == "social_preferences":
        values = data.model_dump()
        result = await session.execute(
            select(UserSocialPersonalPreferencesModel).where(
                UserSocialPersonalPreferencesModel.user_account_id == account_id
            )
        )
        preferences = result.scalar_one_or_none()
        ethnic_group_preference = values.pop("ethnic_group_preference")
        model_values = {
            **values,
            "ethnic_group_proference": ethnic_group_preference,
        }
        if preferences is None:
            session.add(
                UserSocialPersonalPreferencesModel(
                    **model_values,
                    user_account_id=account_id,
                )
            )
        else:
            for key, value in model_values.items():
                setattr(preferences, key, value)
        return

    if step_id == "financial_information":
        values = data.model_dump()
        result = await session.execute(
            select(UserFinancialInformationModel).where(
                UserFinancialInformationModel.user_account_id == account_id
            )
        )
        information = result.scalar_one_or_none()
        if information is None:
            session.add(
                UserFinancialInformationModel(
                    **values,
                    user_account_id=account_id,
                )
            )
        else:
            for key, value in values.items():
                setattr(information, key, value)
        return

    if step_id == "student_details":
        values = data.model_dump()
        result = await session.execute(
            select(StudentUserModel).where(
                StudentUserModel.user_account_id == account_id
            )
        )
        student = result.scalar_one_or_none()
        if student is None:
            session.add(
                StudentUserModel(
                    **values,
                    user_account_id=account_id,
                )
            )
        else:
            for key, value in values.items():
                setattr(student, key, value)
        return

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Unknown onboarding step.",
    )


async def save_onboarding_step(
    step_id: str,
    payload: dict[str, Any],
    session: AsyncSession,
    current_user: UserModel,
) -> dict[str, Any]:
    schema = STEP_SCHEMAS.get(step_id)
    if schema is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unknown onboarding step.",
        )

    try:
        data = schema.model_validate(payload)
    except ValidationError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error.errors(include_context=False),
        ) from error

    state = await _get_or_create_state(session, current_user.id)
    if state.is_complete:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Onboarding is already complete. Start editing before saving.",
        )

    required_steps = await _required_steps(session, current_user.id)
    completed_steps = list(state.completed_steps or [])
    current_index = (
        required_steps.index(state.current_step)
        if state.current_step in required_steps
        else len(required_steps)
    )
    target_index = (
        required_steps.index(step_id) if step_id in required_steps else len(required_steps)
    )

    if step_id not in completed_steps and target_index > current_index:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Complete {state.current_step} before saving {step_id}.",
        )
    if step_id == "student_details" and step_id not in required_steps:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student details are required only for student users.",
        )

    await _save_step_data(step_id, data, session, current_user)
    if step_id not in completed_steps:
        completed_steps.append(step_id)
    state.completed_steps = completed_steps

    if step_id == "financial_information":
        refreshed_required_steps = list(BASE_REQUIRED_STEPS)
        financial_data = FinancialInformationStep.model_validate(data)
        if financial_data.employment_status == EmploymentStatus.student:
            refreshed_required_steps.append("student_details")
    else:
        refreshed_required_steps = await _required_steps(session, current_user.id)
    if state.current_step == step_id:
        step_index = refreshed_required_steps.index(step_id)
        state.current_step = (
            refreshed_required_steps[step_index + 1]
            if step_index + 1 < len(refreshed_required_steps)
            else READY_TO_SUBMIT
        )
    elif (
        state.current_step == READY_TO_SUBMIT
        or state.current_step not in refreshed_required_steps
    ):
        state.current_step = next(
            (
                step
                for step in refreshed_required_steps
                if step not in completed_steps
            ),
            READY_TO_SUBMIT,
        )
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The submitted information conflicts with existing user data.",
        ) from error

    return _state_response(state, refreshed_required_steps)


async def previous_onboarding_step(
    session: AsyncSession, current_user: UserModel
) -> dict[str, Any]:
    state = await _get_or_create_state(session, current_user.id)
    if state.is_complete:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Onboarding is already complete.",
        )

    required_steps = await _required_steps(session, current_user.id)
    current_index = (
        required_steps.index(state.current_step)
        if state.current_step in required_steps
        else len(required_steps)
    )
    if current_index == 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already at the first onboarding step.",
        )

    state.current_step = required_steps[current_index - 1]
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Onboarding state changed concurrently; retry the request.",
        ) from error

    return _state_response(state, required_steps)


async def submit_onboarding(
    session: AsyncSession, current_user: UserModel
) -> UserOnboardingStateModel:
    state = await _get_or_create_state(session, current_user.id)
    if state.is_complete:
        return state

    required_steps = await _required_steps(session, current_user.id)
    completed_steps = set(state.completed_steps or [])
    missing_steps = [
        step for step in required_steps if step not in completed_steps
    ]
    if missing_steps:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "message": "Complete all required onboarding steps before submitting.",
                "missing_steps": missing_steps,
            },
        )

    now = datetime.now(timezone.utc)
    state.is_complete = True
    state.current_step = "completed"
    state.completed_at = now
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Onboarding state changed concurrently; retry the request.",
        ) from error
    return state


async def get_onboarding_step_data(
    step_id: str, session: AsyncSession, current_user: UserModel
) -> dict[str, Any] | None:
    if step_id not in STEP_SCHEMAS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unknown onboarding step.",
        )
    account_id = current_user.id

    if step_id == "personal_address":
        personal_result = await session.execute(
            select(UserPersonalInfoModel).where(
                UserPersonalInfoModel.user_account_id == account_id
            )
        )
        address_result = await session.execute(
            select(UserAddressModel).where(
                UserAddressModel.user_account_id == account_id,
                UserAddressModel.is_primary.is_(True),
            )
        )
        personal = personal_result.scalar_one_or_none()
        address = address_result.scalar_one_or_none()
        if personal is None and address is None:
            return None
        if personal is None or address is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Personal and primary address data are incomplete.",
            )
        lga_state_result = await session.execute(
            select(LGAModel.state_id).where(LGAModel.id == address.lga_id)
        )
        state_id = lga_state_result.scalar_one_or_none()
        if state_id is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The saved local government area no longer exists.",
            )
        return {
            "telephone": personal.telephone,
            "DOB": personal.DOB,
            "street": address.street,
            "city": address.city,
            "state_id": state_id,
            "lga_id": address.lga_id,
            "is_primary": address.is_primary,
        }

    model_by_step: dict[str, type[Any]] = {
        "living_preferences": UserLivingPreferencesModel,
        "social_preferences": UserSocialPersonalPreferencesModel,
        "financial_information": UserFinancialInformationModel,
        "student_details": StudentUserModel,
    }
    if step_id == "lifestyle_additional":
        lifestyle_result = await session.execute(
            select(UserLifestylePreferencesModel).where(
                UserLifestylePreferencesModel.user_account_id == account_id
            )
        )
        additional_result = await session.execute(
            select(UserAdditionalPreferencesModel).where(
                UserAdditionalPreferencesModel.user_account_id == account_id
            )
        )
        lifestyle = lifestyle_result.scalar_one_or_none()
        additional = additional_result.scalar_one_or_none()
        if lifestyle is None and additional is None:
            return None
        if lifestyle is None or additional is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Lifestyle and additional preference data are incomplete.",
            )
        return {
            "cooking_habit": _enum_value(lifestyle.cooking_habits),
            "smoking_habit": _enum_value(lifestyle.smoking_habits),
            "pet_ownership": _enum_value(lifestyle.pet_ownership),
            "typical_sleep_schedule": _enum_value(lifestyle.typical_sleep_schedule),
            "cleanliness_level": _enum_value(lifestyle.cleanliness),
            "guest_policy": _enum_value(lifestyle.guest_policy),
            "noise_tolerance": _enum_value(lifestyle.noise_tolerance),
            "work_from_home_frequency": _enum_value(
                lifestyle.work_from_home_frequency
            ),
            "study_from_home_frequency": _enum_value(
                lifestyle.study_from_home_frequency
            ),
            "work_schedule": _enum_value(lifestyle.work_schedule),
            "age_range_of_preferred_co_renters": _enum_value(
                additional.age_range_of_preferred_co_renters
            ),
            "utility_sharing_preferences": _enum_value(
                additional.utility_sharing_preferences
            ),
            "preferred_gender_of_co_renters": _enum_value(
                additional.preferred_gender_of_co_renters
            ),
            "shared_space_expectations": additional.shared_space_expectations,
        }

    result = await session.execute(
        select(model_by_step[step_id]).where(
            model_by_step[step_id].user_account_id == account_id
        )
    )
    row = result.scalar_one_or_none()
    if row is None:
        return None

    if step_id == "living_preferences":
        return {
            "preferred_location_or_neighbourhood": row.preferred_location_or_neighbourhood,
            "preferred_rent_payment_interval": _enum_value(
                row.preferred_rent_payment_interval
            ),
            "required_furnished_state": _enum_value(row.required_furnished_state),
            "preferred_number_of_co_renters": row.preferred_number_of_co_renter,
            "required_shared_bathroom": row.prefer_shared_bathroom,
            "required_parking_lots": row.require_parking_lots,
        }
    if step_id == "social_preferences":
        return {
            "english_language_level": _enum_value(row.english_language_level),
            "indigenous_language_spoken": row.indigenous_language_spoken,
            "can_speak_nigerian_pidgin_english": row.can_speak_nigerian_pidgin_english,
            "hobbies": row.hobbies,
            "social_media_profile_link": row.social_media_profile_link,
            "religious_preference": _enum_value(row.religious_preference),
            "ethnic_group_preference": row.ethnic_group_proference,
        }
    if step_id == "financial_information":
        return {
            "employment_status": _enum_value(row.employment_status),
            "annual_rent_budget_range": _enum_value(row.annual_rent_budget_range),
        }
    return {
        "institution_name": row.institution_name,
        "course_of_study": row.course_of_study,
        "year_of_study": row.year_of_study,
    }
