import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

export const ACCESS_TOKEN_STORAGE_KEY = "space-padi-access-token";

interface AuthState {
  accessToken: string | null;
  isHydrated: boolean;
}

const initialState: AuthState = {
  accessToken: null,
  isHydrated: false,
};

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    setAccessToken(state, action: PayloadAction<string>) {
      state.accessToken = action.payload;
      state.isHydrated = true;
    },
    hydrateAccessToken(state, action: PayloadAction<string | null>) {
      state.accessToken = action.payload;
      state.isHydrated = true;
    },
    clearAccessToken(state) {
      state.accessToken = null;
      state.isHydrated = true;
    },
  },
});

export const {
  clearAccessToken,
  hydrateAccessToken,
  setAccessToken,
} = authSlice.actions;
export default authSlice.reducer;
