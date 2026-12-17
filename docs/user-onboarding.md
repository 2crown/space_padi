# User onboarding API

Onboarding starts after account creation and requires an authenticated user.
Profile data is saved to its existing tables one stage at a time; the onboarding
state records progress and is separate from the profile data.

## Endpoints

- `GET /api/onboarding` creates or returns the current user's onboarding state.
- `GET /api/onboarding/steps/{step_id}` returns saved data for a stage, or `null`
  when it has not been saved.
- `PUT /api/onboarding/steps/{step_id}` validates and saves the current stage,
  then advances to the next required stage. It creates a stage record when
  missing and updates the existing record when editing.
- `POST /api/onboarding/edit` reopens a completed profile at the first stage
  without deleting saved data.
- `POST /api/onboarding/previous` moves back one stage without deleting saved data.
- `POST /api/onboarding/submit` marks onboarding complete once all required
  stages have been saved.

Stage IDs, in order:

1. `personal_address`
2. `lifestyle_additional`
3. `living_preferences`
4. `social_preferences`
5. `financial_information`
6. `student_details` (required only when employment status is `student`)

Every `PUT` request body contains that stage's fields directly. For example:

```json
{
  "employment_status": "student",
  "annual_rent_budget_range": "below 100k"
}
```

Saving a stage updates the matching profile records, so users can return to a
previous stage and revise their answers. A completed profile can be reopened
with the edit endpoint; users can then revise and resubmit it. The final submit
endpoint only marks the onboarding state complete; it does not create duplicate
profile records.

Apply the database migration before deploying:

```bash
alembic upgrade head
```
