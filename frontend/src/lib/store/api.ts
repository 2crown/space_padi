import axios, { type Method } from "axios";
import {
  createApi,
  type BaseQueryFn,
} from "@reduxjs/toolkit/query/react";

import type { OnboardingFormValues, OnboardingStepId } from "@/lib/onboarding-schema";


interface AxiosBaseQueryArgs {
  url: string;
  method?: Method;
  data?: unknown;
  params?: Record<string, unknown>;
}

interface ApiError {
  status: number | "FETCH_ERROR";
  data: unknown;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: {
    id: number;
    email: string;
    first_name: string;
    middle_name: string | null;
    last_name: string;
    roles: string[];
  };
}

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

export interface LocalGovernmentArea {
  id: number;
  name: string;
  code: string;
  state_id: number;
}

export interface StateOption {
  id: number;
  name: string;
  code: string;
}

function getAccessToken(state: unknown): string | null {
  if (typeof state !== "object" || state === null || !("auth" in state)) {
    return null;
  }

  const auth = state.auth;
  if (typeof auth !== "object" || auth === null || !("accessToken" in auth)) {
    return null;
  }

  return typeof auth.accessToken === "string" ? auth.accessToken : null;
}

const axiosBaseQuery: BaseQueryFn<AxiosBaseQueryArgs, unknown, ApiError> = async (
  { url, method = "GET", data, params },
  { getState },
) => {
  const token = getAccessToken(getState());

  try {
    const response = await axios({
      baseURL:
        process.env.NEXT_PUBLIC_FASTAPI_BASE_URL ?? "http://localhost:8000",
      url,
      method,
      data,
      params,
      headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      timeout: 20000,
    });

    return { data: response.data };
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      return {
        error: {
          status: error.response?.status ?? "FETCH_ERROR",
          data: error.response?.data ?? error.message,
        },
      };
    }

    return {
      error: {
        status: "FETCH_ERROR",
        data: error instanceof Error ? error.message : "Unexpected API error.",
      },
    };
  }
};

export const onboardingApi = createApi({
  reducerPath: "fastApi",
  baseQuery: axiosBaseQuery,
  tagTypes: ["OnboardingState", "OnboardingStep", "LocalGovernmentAreas"],
  endpoints: (builder) => ({
    login: builder.mutation<
      LoginResponse,
      { email: string; password: string }
    >({
      query: (credentials) => ({
        url: "/api/auth/login",
        method: "POST",
        data: credentials,
      }),
    }),
    register: builder.mutation<LoginResponse, {
      email:string, 
      first_name:string, 
      middle_name: string, 
      last_name:string, 
      password:string, 
      password_confirmation:string
    }>({
      query: (payload) => ({
        url: "/api/users",
        method: "POST",
        data: payload
      })

    }),

    getOnboardingState: builder.query<OnboardingState, void>({
      query: () => ({ url: "/api/onboarding" }),
      providesTags: ["OnboardingState"],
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
    getStates: builder.query<StateOption[], void>({
      query: () => ({ url: "/api/states/" }),
    }),
    getLocalGovernmentAreas: builder.query<LocalGovernmentArea[], number>({
      query: (stateId) => ({
        url: "/api/lgas/",
        params: { state_id: stateId },
      }),
      providesTags: (_result, _error, stateId) => [
        { type: "LocalGovernmentAreas", id: stateId },
      ],
    }),
  }),
});

export const {
  useGetLocalGovernmentAreasQuery,
  useGetOnboardingStateQuery,
  useGetOnboardingStepQuery,
  useGetStatesQuery,
  useLoginMutation,
  useRegisterMutation,
  usePreviousOnboardingStepMutation,
  useSaveOnboardingStepMutation,
  useSubmitOnboardingMutation,
} = onboardingApi;
