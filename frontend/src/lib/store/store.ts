import { configureStore } from "@reduxjs/toolkit";

import authReducer from "@/lib/store/auth-slice";
import { onboardingApi } from "@/lib/store/api";

export function makeStore() {
  return configureStore({
    reducer: {
      auth: authReducer,
      [onboardingApi.reducerPath]: onboardingApi.reducer,
    },
    middleware: (getDefaultMiddleware) =>
      getDefaultMiddleware().concat(onboardingApi.middleware),
  });
}

export type AppStore = ReturnType<typeof makeStore>;
export type RootState = ReturnType<AppStore["getState"]>;
export type AppDispatch = AppStore["dispatch"];
