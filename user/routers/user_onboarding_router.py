from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session
from lib.authentication import get_current_user
from user.models.user_account_model import UserModel
from user.schemas.user_onboarding import (
    OnboardingStateResponse,
    OnboardingStepResponse,
    OnboardingSubmissionResponse,
)
from user.services.user_onboarding_service import (
    AVAILABLE_STEPS,
    get_onboarding_state,
    get_onboarding_step_data,
    previous_onboarding_step,
    save_onboarding_step,
    start_onboarding_edit,
    submit_onboarding,
)

onboarding_router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


@onboarding_router.get("", response_model=OnboardingStateResponse)
async def read_onboarding_state(
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> OnboardingStateResponse:
    return OnboardingStateResponse.model_validate(
        await get_onboarding_state(session, current_user)
    )


@onboarding_router.post("/edit", response_model=OnboardingStateResponse)
async def start_onboarding_edit_route(
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> OnboardingStateResponse:
    return OnboardingStateResponse.model_validate(
        await start_onboarding_edit(session, current_user)
    )


@onboarding_router.get(
    "/steps/{step_id}", response_model=OnboardingStepResponse
)
async def read_onboarding_step(
    step_id: str,
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> OnboardingStepResponse:
    if step_id not in AVAILABLE_STEPS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unknown onboarding step.",
        )
    return OnboardingStepResponse(
        step=step_id,
        data=await get_onboarding_step_data(step_id, session, current_user),
    )


@onboarding_router.put(
    "/steps/{step_id}", response_model=OnboardingStateResponse
)
async def save_onboarding_step_route(
    step_id: str,
    payload: dict[str, object],
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> OnboardingStateResponse:
    return OnboardingStateResponse.model_validate(
        await save_onboarding_step(step_id, payload, session, current_user)
    )


@onboarding_router.post(
    "/previous", response_model=OnboardingStateResponse
)
async def move_to_previous_step(
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> OnboardingStateResponse:
    return OnboardingStateResponse.model_validate(
        await previous_onboarding_step(session, current_user)
    )


@onboarding_router.post(
    "/submit", response_model=OnboardingSubmissionResponse
)
async def submit_onboarding_route(
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> OnboardingSubmissionResponse:
    state = await submit_onboarding(session, current_user)
    if state.completed_at is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Onboarding was submitted without a completion timestamp.",
        )
    return OnboardingSubmissionResponse(
        message="Onboarding completed",
        is_complete=True,
        completed_at=state.completed_at,
    )
