import { baseApi } from "@/lib/store/api";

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

export const locationsApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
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
  useGetStatesQuery,
} = locationsApi;
