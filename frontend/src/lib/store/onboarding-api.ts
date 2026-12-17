import type { OnboardingFormValues, OnboardingStepId } from "@/lib/onboarding-schema";
import { baseApi } from "@/lib/store/api";

export interface OnboardingState {
  public_id: string;
  current_step: string;
  available_steps: string[];
  required_steps: string[];
  completed_steps: string[];
  is_complete: boolean;
  can_submit: boolean;
  created_at: string;
  updated_at: string;
}

export interface OnboardingStepResponse {
  step: OnboardingStepId;
  data: Partial<OnboardingFormValues> | null;
}

export interface OnboardingSubmissionResponse {
  message: string;
  is_complete: true;
  completed_at: string;
}

export const onboardingApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    getOnboardingState: builder.query<OnboardingState, void>({
      query: () => ({ url: "/api/onboarding" }),
      providesTags: ["OnboardingState"],
    }),
    startOnboardingEdit: builder.mutation<OnboardingState, void>({
      query: () => ({
        url: "/api/onboarding/edit",
        method: "POST",
      }),
      invalidatesTags: ["OnboardingState"],
    }),
    getOnboardingStep: builder.query<OnboardingStepResponse, OnboardingStepId>({
      query: (step) => ({ url: `/api/onboarding/steps/${step}` }),
      providesTags: (_result, _error, step) => [
        { type: "OnboardingStep", id: step },
      ],
    }),
    saveOnboardingStep: builder.mutation<
      OnboardingState,
      { step: OnboardingStepId; data: Record<string, unknown> }
    >({
      query: ({ step, data }) => ({
        url: `/api/onboarding/steps/${step}`,
        method: "PUT",
        data,
      }),
      invalidatesTags: ["OnboardingState", "OnboardingStep"],
    }),
    previousOnboardingStep: builder.mutation<OnboardingState, void>({
      query: () => ({
        url: "/api/onboarding/previous",
        method: "POST",
      }),
      invalidatesTags: ["OnboardingState"],
    }),
    submitOnboarding: builder.mutation<OnboardingSubmissionResponse, void>({
      query: () => ({
        url: "/api/onboarding/submit",
        method: "POST",
      }),
      invalidatesTags: ["OnboardingState"],
    }),
  }),
});

export const {
  useGetOnboardingStateQuery,
  useGetOnboardingStepQuery,
  usePreviousOnboardingStepMutation,
  useSaveOnboardingStepMutation,
  useStartOnboardingEditMutation,
  useSubmitOnboardingMutation,
} = onboardingApi;
