"use client";

import { useEffect } from "react";
import { useSession } from "next-auth/react";

import { setAuthenticatedCookie } from "@/lib/auth-cookie";
import { ACCESS_TOKEN_STORAGE_KEY, setAccessToken } from "@/lib/store/auth-slice";
import { useAppDispatch } from "@/lib/store/hooks";

export function AuthSessionBridge() {
  const { data: session, status } = useSession();
  const dispatch = useAppDispatch();
  const accessToken = session?.accessToken;

  useEffect(() => {
    if (status !== "authenticated" || !accessToken) {
      return;
    }

    window.localStorage.setItem(ACCESS_TOKEN_STORAGE_KEY, accessToken);
    setAuthenticatedCookie();
    dispatch(setAccessToken(accessToken));
  }, [accessToken, dispatch, status]);

  return null;
}
