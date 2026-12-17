"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  Check,
  CircleUserRound,
  LogOut,
  MapPin,
  Sparkles,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  clearAuthenticatedCookie,
  setAuthenticatedCookie,
} from "@/lib/auth-cookie";
import {
  ACCESS_TOKEN_STORAGE_KEY,
  clearAccessToken,
  hydrateAccessToken,
} from "@/lib/store/auth-slice";
import { useGetCurrentUserQuery } from "@/lib/store/auth-api";
import { baseApi } from "@/lib/store/api";
import {
  onboardingApi,
  useGetOnboardingStateQuery,
  useStartOnboardingEditMutation,
} from "@/lib/store/onboarding-api";
import { useAppDispatch, useAppSelector } from "@/lib/store/hooks";

function ProfileSkeleton() {
  return (
    <main
      className="min-h-screen flex-1 bg-muted/30"
      role="status"
      aria-busy="true"
      aria-label="Loading dashboard"
    >
      <header className="border-b bg-background">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
          <Skeleton className="h-6 w-32" />
          <Skeleton className="h-8 w-24 rounded-lg" />
        </div>
      </header>
      <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6 sm:py-12">
        <section className="flex flex-col justify-between gap-6 rounded-3xl bg-blue-600 px-6 py-8 sm:flex-row sm:items-center sm:px-10 sm:py-10">
          <div className="w-full space-y-4">
            <Skeleton className="h-4 w-44 bg-primary-foreground/20" />
            <Skeleton className="h-9 w-64 bg-primary-foreground/20 sm:w-80" />
            <Skeleton className="h-4 w-full max-w-xl bg-primary-foreground/20" />
          </div>
          <Skeleton className="size-16 shrink-0 rounded-2xl bg-primary-foreground/20 sm:size-20" />
        </section>
        <section className="grid gap-6 lg:grid-cols-[1.4fr_0.8fr]">
          <article className="space-y-6 rounded-2xl border bg-card p-6 shadow-sm sm:p-8">
            <Skeleton className="h-5 w-40" />
            <Skeleton className="h-8 w-64" />
            <Skeleton className="h-4 w-full max-w-lg" />
            <Skeleton className="h-2 w-full" />
            <div className="grid gap-3 sm:grid-cols-2">
              <Skeleton className="h-12 w-full rounded-xl" />
              <Skeleton className="h-12 w-full rounded-xl" />
              <Skeleton className="h-12 w-full rounded-xl" />
              <Skeleton className="h-12 w-full rounded-xl" />
            </div>
          </article>
          <aside className="space-y-4">
            <article className="space-y-5 rounded-2xl border bg-card p-6 shadow-sm">
              <Skeleton className="h-6 w-36" />
              <Skeleton className="h-4 w-24" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-3/4" />
            </article>
            <article className="space-y-4 rounded-2xl border bg-card p-6 shadow-sm">
              <Skeleton className="h-6 w-40" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-2/3" />
            </article>
          </aside>
        </section>
      </div>
    </main>
  );
}

export function Profile() {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const accessToken = useAppSelector((state) => state?.auth?.accessToken);
  const authHydrated = useAppSelector((state) => state?.auth?.isHydrated);
  const testuser = useGetCurrentUserQuery();
  if (process.env.STAGE === "development") {
    console.log({ testuser });
  }

  useEffect(() => {
    const savedToken = window.localStorage.getItem(ACCESS_TOKEN_STORAGE_KEY);
    if (savedToken) {
      setAuthenticatedCookie();
    } else {
      clearAuthenticatedCookie();
    }
    dispatch(hydrateAccessToken(savedToken));
  }, [dispatch]);

  const queryOptions = { skip: !authHydrated || !accessToken };
  const userQuery = useGetCurrentUserQuery(undefined, queryOptions);
  const onboardingQuery = useGetOnboardingStateQuery(undefined, queryOptions);
  const [startOnboardingEdit, startOnboardingEditResult] =
    useStartOnboardingEditMutation();
  const [editError, setEditError] = useState<string | null>(null);

  useEffect(() => {
    if (authHydrated && !accessToken) {
      router.replace("/onboarding");
    }
  }, [accessToken, authHydrated, router]);

  const signOut = () => {
    window.localStorage.removeItem(ACCESS_TOKEN_STORAGE_KEY);
    clearAuthenticatedCookie();
    dispatch(clearAccessToken());
    dispatch(baseApi.util.resetApiState());
    router.replace("/onboarding");
  };

  const reviewProfile = async () => {
    setEditError(null);
    try {
      const updatedState = await startOnboardingEdit().unwrap();
      dispatch(
        onboardingApi.util.updateQueryData(
          "getOnboardingState",
          undefined,
          () => updatedState,
        ),
      );
      router.push("/onboarding");
    } catch {
      setEditError("Could not open your profile for editing. Please try again.");
    }
  };

  if (!authHydrated || !accessToken || userQuery?.isLoading) {
    return <ProfileSkeleton />;
  }

  if (userQuery?.error || !userQuery?.currentData) {
    return (
      <main className="grid min-h-screen place-items-center bg-muted/30 px-4 py-12">
        <section className="w-full max-w-md space-y-4 rounded-2xl border bg-card p-6 shadow-sm">
          <h1 className="text-xl font-semibold">
            We couldn&apos;t load your account
          </h1>
          <p className="text-sm text-muted-foreground">
            Your session may have expired. Sign in again to continue.
          </p>
          <div className="flex gap-3">
            <Button onClick={() => void userQuery.refetch()}>Try again</Button>
            <Button variant="outline" onClick={signOut}>
              Sign in
            </Button>
          </div>
        </section>
      </main>
    );
  }

  const user = userQuery?.currentData;
  const name = [user?.first_name, user?.last_name].filter(Boolean).join(" ");
  const onboarding = onboardingQuery?.currentData;
  const totalSteps = onboarding?.required_steps?.length ?? 0;
  const completedSteps = onboarding?.completed_steps?.length ?? 0;
  const completion =
    totalSteps > 0 ? Math.round((completedSteps / totalSteps) * 100) : 0;

  return (
    <main className="min-h-screen flex-1 bg-muted/30">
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

      <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6 sm:py-12">
        <section className="flex flex-col justify-between gap-6 rounded-3xl bg-blue-600 px-6 py-8 text-primary-foreground sm:flex-row sm:items-center sm:px-10 sm:py-10">
          <div>
            <p className="flex items-center gap-2 text-sm font-medium opacity-80">
              <Sparkles aria-hidden="true" className="size-4" />
              Your Space Padi dashboard
            </p>
            <h1 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">
              Welcome, {name || "Padi"}!
            </h1>
            <p className="mt-3 max-w-xl text-sm opacity-80 sm:text-base">
              Your account is ready. Finish setting up your profile to find
              people and spaces that fit you.
            </p>
          </div>
          <div className="grid size-16 shrink-0 place-items-center self-start rounded-2xl bg-primary-foreground/10 sm:size-20 sm:self-center">
            <CircleUserRound aria-hidden="true" className="size-9 sm:size-11" />
          </div>
        </section>

        <section className="grid gap-6 lg:grid-cols-[1.4fr_0.8fr]">
          <article className="space-y-6 rounded-2xl border bg-card p-6 shadow-sm sm:p-8">
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-sm font-medium text-primary">
                  Profile setup
                </p>
                <h2 className="mt-1 text-xl font-semibold">
                  {onboarding?.is_complete
                    ? "Your profile is complete"
                    : "Make your profile stand out"}
                </h2>
                <p className="mt-2 text-sm text-muted-foreground">
                  {onboarding?.is_complete
                    ? "You’re ready to explore Space Padi."
                    : "A few details help us connect you with the right people and places."}
                </p>
              </div>
              {onboardingQuery.isLoading ? (
                <Skeleton className="h-7 w-20 rounded-full" />
              ) : (
                <span className="rounded-full bg-muted px-3 py-1 text-sm font-medium">
                  {onboarding?.is_complete ? "Complete" : `${completion}%`}
                </span>
              )}
            </div>

            {onboardingQuery.isLoading ? (
              <Skeleton className="h-2 w-full rounded-full" />
            ) : (
              <div
                className="h-2 overflow-hidden rounded-full bg-muted"
                role="progressbar"
                aria-label="Profile completion"
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={completion}
              >
                <div
                  className="h-full rounded-full bg-green-500 transition-[width]"
                  style={{ width: `${completion}%` }}
                />
              </div>
            )}

            {onboardingQuery.isLoading ? (
              <div className="grid gap-3 sm:grid-cols-2">
                <Skeleton className="h-12 w-full rounded-xl" />
                <Skeleton className="h-12 w-full rounded-xl" />
                <Skeleton className="h-12 w-full rounded-xl" />
                <Skeleton className="h-12 w-full rounded-xl" />
              </div>
            ) : onboarding?.required_steps.length ? (
              <ul className="grid gap-3 sm:grid-cols-2">
                {onboarding.required_steps.map((step) => {
                  const isComplete = onboarding.completed_steps.includes(step);
                  return (
                    <li
                      key={step}
                      className="flex items-center gap-3 rounded-xl bg-muted/50 px-4 py-3 text-sm"
                    >
                      <span className="grid size-6 shrink-0 place-items-center rounded-full bg-background">
                        {isComplete ? (
                          <Check
                            aria-label="Complete"
                            className="size-4 text-primary"
                          />
                        ) : (
                          <span
                            aria-label="Not complete"
                            className="size-2 rounded-full bg-muted-foreground/50"
                          />
                        )}
                      </span>
                      <span className="capitalize">
                        {step.replaceAll("_", " ")}
                      </span>
                    </li>
                  );
                })}
              </ul>
            ) : onboardingQuery.isError ? (
              <p className="text-sm text-muted-foreground">
                Your profile progress is temporarily unavailable.
              </p>
            ) : null}

            {onboarding?.is_complete ? (
              <Button
                className="w-full sm:w-auto"
                onClick={() => void reviewProfile()}
                disabled={startOnboardingEditResult.isLoading}
              >
                {startOnboardingEditResult.isLoading
                  ? "Opening profile..."
                  : "Review your profile"}
                <ArrowRight aria-hidden="true" />
              </Button>
            ) : (
              <Button asChild className="w-full sm:w-auto">
                <Link href="/onboarding">
                  Continue profile setup
                  <ArrowRight aria-hidden="true" />
                </Link>
              </Button>
            )}
            {editError && (
              <p role="alert" className="text-sm text-destructive">
                {editError}
              </p>
            )}
          </article>

          <aside className="space-y-4">
            <article className="rounded-2xl border bg-card p-6 shadow-sm">
              <div className="flex items-center gap-3">
                <span className="grid size-10 place-items-center rounded-xl bg-muted">
                  <CircleUserRound
                    aria-hidden="true"
                    className="size-5 text-primary"
                  />
                </span>
                <div>
                  <h2 className="font-semibold">Account details</h2>
                  <p className="text-sm text-muted-foreground">
                    Your sign-in information
                  </p>
                </div>
              </div>
              <dl className="mt-5 space-y-3 text-sm">
                <div>
                  <dt className="text-muted-foreground">Name</dt>
                  <dd className="mt-1 font-medium">{name || "Not provided"}</dd>
                </div>
                <div>
                  <dt className="text-muted-foreground">Email</dt>
                  <dd className="mt-1 break-all font-medium">{user.email}</dd>
                </div>
              </dl>
            </article>

            <article className="rounded-2xl border bg-card p-6 shadow-sm">
              <div className="flex items-center gap-3">
                <span className="grid size-10 place-items-center rounded-xl bg-muted">
                  <MapPin aria-hidden="true" className="size-5 text-primary" />
                </span>
                <div>
                  <h2 className="font-semibold">Your next step</h2>
                  <p className="text-sm text-muted-foreground">
                    Complete your profile
                  </p>
                </div>
              </div>
              <p className="mt-4 text-sm leading-6 text-muted-foreground">
                Add your preferences and location so your Space Padi experience
                can be tailored to you.
              </p>
              <Link
                href="/onboarding"
                className="mt-4 inline-flex items-center gap-2 text-sm font-medium text-primary hover:underline"
              >
                Go to onboarding{" "}
                <ArrowRight aria-hidden="true" className="size-4" />
              </Link>
            </article>
          </aside>
        </section>
      </div>
    </main>
  );
}
