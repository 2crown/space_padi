import axios, { type Method } from "axios";
import {
  createApi,
  type BaseQueryFn,
} from "@reduxjs/toolkit/query/react";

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

export const baseApi = createApi({
  reducerPath: "fastApi",
  baseQuery: axiosBaseQuery,
  tagTypes: ["OnboardingState", "OnboardingStep", "LocalGovernmentAreas"],
  endpoints: () => ({}),
});
