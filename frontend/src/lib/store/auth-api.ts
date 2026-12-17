import { baseApi } from "@/lib/store/api";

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

export interface AuthenticatedUser {
  id: number;
  public_id: string;
  email: string;
  first_name: string;
  middle_name: string | null;
  last_name: string;
  created_at: string;
  updated_at: string;
}

export const authApi = baseApi.injectEndpoints({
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
    
    register: builder.mutation<
      LoginResponse,
      {
        email: string;
        first_name: string;
        middle_name: string;
        last_name: string;
        password: string;
        password_confirmation: string;
      }
    >({
      query: (payload) => ({
        url: "/api/users",
        method: "POST",
        data: payload,
      }),
    }),
    getCurrentUser: builder.query<AuthenticatedUser, void>({
      query: () => ({ url: "/api/auth/me" }),
    }),
  }),
});

export const {
  useGetCurrentUserQuery,
  useLoginMutation,
  useRegisterMutation,
} = authApi;
