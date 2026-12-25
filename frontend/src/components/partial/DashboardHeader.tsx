"use client";
import Link from "next/link";
import { Button } from "../ui/button";
import { LogOut } from "lucide-react";

import {
  clearAuthenticatedCookie,
  setAuthenticatedCookie,
} from "@/lib/auth-cookie";
import {
  ACCESS_TOKEN_STORAGE_KEY,
  clearAccessToken,
  hydrateAccessToken,
} from "@/lib/store/auth-slice";
import { signOut as signOutNextAuth, useSession } from "next-auth/react";

import { useAppDispatch, useAppSelector } from "@/lib/store/hooks";

import { baseApi } from "@/lib/store/api";
import { useGetCurrentUserQuery } from "@/lib/store/auth-api";
import { useRouter } from "next/navigation";

const DashboardHeader = () => {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const { status: nextAuthStatus } = useSession();
  const accessToken = useAppSelector((state) => state?.auth?.accessToken);
  const authHydrated = useAppSelector((state) => state?.auth?.isHydrated);
  const testuser = useGetCurrentUserQuery(undefined, {
    skip: !authHydrated || !accessToken,
  });
  if (process.env.STAGE === "development") {
    console.log({ testuser });
  }

  const signOut = () => {
    window.localStorage.removeItem(ACCESS_TOKEN_STORAGE_KEY);
    clearAuthenticatedCookie();
    void signOutNextAuth({ redirect: false });
    dispatch(clearAccessToken());
    dispatch(baseApi.util.resetApiState());
    router.replace("/login");
  };

  return (
    <header className="border-b bg-background">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
        <Link href="/" className="text-lg font-semibold tracking-tight">
          Space Padi
        </Link>
        <Button variant="outline" onClick={signOut}>
          <LogOut aria-hidden="true" />
          Sign out
        </Button>
      </div>
    </header>
  );
};

export default DashboardHeader;
