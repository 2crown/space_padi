"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useMemo, useState } from "react";
import {
  useForm,
  type SubmitHandler,
  type UseFormRegister,
} from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  clearAuthenticatedCookie,
  setAuthenticatedCookie,
} from "@/lib/auth-cookie";
import {
  getStepDefaults,
  getStepSchema,
  onboardingFields,
  onboardingStepTitles,
  onboardingSteps,
  type OnboardingField,
  type OnboardingFormValues,
  type OnboardingStepId,
} from "@/lib/onboarding-schema";
import {
  ACCESS_TOKEN_STORAGE_KEY,
  clearAccessToken,
  hydrateAccessToken,
  setAccessToken,
} from "@/lib/store/auth-slice";
import { useLoginMutation } from "@/lib/store/auth-api";
import { baseApi } from "@/lib/store/api";
import {
  onboardingApi,
  useGetOnboardingStateQuery,
  useGetOnboardingStepQuery,
  usePreviousOnboardingStepMutation,
  useSaveOnboardingStepMutation,
  useStartOnboardingEditMutation,
  useSubmitOnboardingMutation,
} from "@/lib/store/onboarding-api";
import {
  useGetLocalGovernmentAreasQuery,
  useGetStatesQuery,
} from "@/lib/store/locations-api";
import { useAppDispatch, useAppSelector } from "@/lib/store/hooks";
import Link from "next/link";
import { useRouter } from "next/navigation";

const loginSchema = z.object({
  email: z.email("Enter a valid email address."),
  password: z.string().min(8, "Password must be at least 8 characters."),
});

type LoginValues = z.infer<typeof loginSchema>;

function isOnboardingStep(value: string | undefined): value is OnboardingStepId {
  return onboardingSteps.some((step) => step === value);
}

function getLgaPlaceholder(
  hasSelectedState: boolean,
  isFetching: boolean,
): string {
  if (!hasSelectedState) {
    return "Select a state first";
  }
  if (isFetching) {
    return "Loading local government areas...";
  }
  return "Select an option";
}

function getErrorMessage(error: unknown): string {
  if (typeof error !== "object" || error === null || !("data" in error)) {
    return error instanceof Error ? error.message : "The request failed.";
  }

  const { data } = error;
  if (typeof data === "string") {
    return data;
  }
  if (typeof data !== "object" || data === null || !("detail" in data)) {
    return "The request failed. Please try again.";
  }

  const { detail } = data;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) =>
        typeof item === "object" &&
        item !== null &&
        "msg" in item &&
        typeof item.msg === "string"
          ? item.msg
          : "Please check the submitted information.",
      )
      .join(" ");
  }
  if (
    typeof detail === "object" &&
    detail !== null &&
    "message" in detail &&
    typeof detail.message === "string"
  ) {
    return detail.message;
  }
  return "The request failed. Please try again.";
}

function Alert({ children }: { children: string }) {
  return (
    <p
      role="alert"
      className="rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive"
    >
      {children}
    </p>
  );
}

function LoginForm() {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const [login, loginResult] = useLoginMutation();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const {
    formState: { errors, isSubmitting },
    handleSubmit,
    register,
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const onSubmit: SubmitHandler<LoginValues> = async (credentials) => {
    setErrorMessage(null);
    try {
      const response = await login(credentials).unwrap();
      window.localStorage.setItem(
        ACCESS_TOKEN_STORAGE_KEY,
        response.access_token,
      );
      setAuthenticatedCookie();
      dispatch(setAccessToken(response.access_token));
      router.replace("/dashboard");
    } catch (error: unknown) {
      setErrorMessage(getErrorMessage(error));
    }
  };

  return (
    <section className="mx-auto w-full max-w-md rounded-2xl border bg-card p-6 shadow-sm sm:p-8">
      <div className="mb-6">
        <Link href={"/"} className="text-sm font-medium text-primary">Space Padi</Link>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight">
          Sign in to continue
        </h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Use the account you registered with to save your profile stages.
        </p>
      </div>

      <form className="space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
        <div className="space-y-2">
          <label className="text-sm font-medium" htmlFor="login-email">
            Email
          </label>
          <input
            id="login-email"
            autoComplete="email"
            type="email"
            {...register("email")}
            aria-invalid={Boolean(errors.email)}
            className="h-11 w-full rounded-lg border bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
          {errors.email?.message && (
            <p className="text-sm text-destructive">{errors.email.message}</p>
          )}
        </div>

        <div className="space-y-2">
          <label className="text-sm font-medium" htmlFor="login-password">
            Password
          </label>
          <input
            id="login-password"
            autoComplete="current-password"
            type="password"
            {...register("password")}
            aria-invalid={Boolean(errors.password)}
            className="h-11 w-full rounded-lg border bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
          {errors.password?.message && (
            <p className="text-sm text-destructive">
              {errors.password.message}
            </p>
          )}
        </div>

        {errorMessage && <Alert>{errorMessage}</Alert>}

        <Button
          className="h-11 w-full"
          type="submit"
          disabled={isSubmitting || loginResult.isLoading}
        >
          {isSubmitting || loginResult.isLoading ? "Signing in..." : "Sign in"}
        </Button>
      </form>
      <p className="text-base mt-4">Haven&apos;t registered? <Link href={'/register'}><Button variant={"link"} className="text-blue-700">Register now</Button></Link></p>
    </section>
  );
}

function StageField({
  field,
  options,
  register,
  error,
  disabled = false,
  loading = false,
  emptyOptionLabel,
  onStateChange,
}: {
  field: OnboardingField;
  options?: { label: string; value: string }[];
  register: UseFormRegister<OnboardingFormValues>;
  error?: string;
  disabled?: boolean;
  loading?: boolean;
  emptyOptionLabel?: string;
  onStateChange?: () => void;
}) {
  const commonClass =
    "min-h-11 w-full rounded-lg border bg-background px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring aria-[invalid=true]:border-destructive";

  if (field.type === "checkbox") {
    return (
      <div className="space-y-1">
        <label className="flex min-h-11 items-center gap-3 text-sm">
          <input
            type="checkbox"
            {...register(field.name)}
            aria-invalid={Boolean(error)}
            className="size-4 rounded border-input accent-primary"
          />
          <span>{field.label}</span>
        </label>
        {error && <p className="text-sm text-destructive">{error}</p>}
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <label
        className="text-sm font-medium"
        htmlFor={loading ? undefined : `field-${field.name}`}
      >
        {field.label}
        {field.required && <span className="ml-1 text-destructive">*</span>}
      </label>

      {field.type === "select" && loading ? (
        <div role="status" aria-busy="true">
          <span className="sr-only">Loading {field.label.toLowerCase()}</span>
          <Skeleton className="h-11 w-full rounded-lg" />
        </div>
      ) : field.type === "select" ? (
        <select
          id={`field-${field.name}`}
          {...register(
            field.name,
            field.name === "lga_id" || field.name === "state_id"
              ? {
                  setValueAs: (value: string) =>
                    value === "" ? undefined : Number(value),
                  ...(field.name === "state_id"
                    ? { onChange: onStateChange }
                    : {}),
                }
              : { setValueAs: (value: string) => value || undefined },
          )}
          disabled={disabled}
          aria-invalid={Boolean(error)}
          className={commonClass}
        >
          <option value="">{emptyOptionLabel ?? "Select an option"}</option>
          {(options ?? field.options ?? []).map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      ) : field.type === "textarea" ? (
        <textarea
          id={`field-${field.name}`}
          rows={4}
          placeholder={field.placeholder}
          {...register(field.name)}
          aria-invalid={Boolean(error)}
          className={commonClass}
        />
      ) : (
        <input
          id={`field-${field.name}`}
          type={field.type}
          min={field.type === "number" ? 0 : undefined}
          step={field.type === "number" ? 1 : undefined}
          placeholder={field.placeholder}
          {...register(
            field.name,
            field.type === "number" ? { valueAsNumber: true } : undefined,
          )}
          aria-invalid={Boolean(error)}
          className={commonClass}
        />
      )}

      {error && <p className="text-sm text-destructive">{error}</p>}
    </div>
  );
}

export function OnboardingFlow() {
  const dispatch = useAppDispatch();
  const accessToken = useAppSelector((state) => state.auth.accessToken);
  const authHydrated = useAppSelector((state) => state.auth.isHydrated);
  const [actionError, setActionError] = useState<string | null>(null);
  const [isSubmitted, setIsSubmitted] = useState(false);

  useEffect(() => {
    const savedToken = window.localStorage.getItem(ACCESS_TOKEN_STORAGE_KEY);
    if (savedToken) {
      setAuthenticatedCookie();
    } else {
      clearAuthenticatedCookie();
    }
    dispatch(hydrateAccessToken(savedToken));
  }, [dispatch]);

  const stateQuery = useGetOnboardingStateQuery(undefined, {
    skip: !authHydrated || !accessToken,
  });
  const activeStep = isOnboardingStep(stateQuery.currentData?.current_step)
    ? stateQuery.currentData.current_step
    : null;
  const statesQuery = useGetStatesQuery(undefined, {
    skip:
      !authHydrated ||
      !accessToken ||
      activeStep !== "personal_address",
  });
  const stepQuery = useGetOnboardingStepQuery(
    activeStep ?? onboardingSteps[0],
    { skip: !accessToken || activeStep === null },
  );
  const [saveStep, saveStepResult] = useSaveOnboardingStepMutation();
  const [goPrevious, previousResult] = usePreviousOnboardingStepMutation();
  const [startEditing, startEditingResult] =
    useStartOnboardingEditMutation();
  const [submitOnboarding, submitResult] = useSubmitOnboardingMutation();

  const schema = useMemo(
    () => getStepSchema(activeStep ?? onboardingSteps[0]),
    [activeStep],
  );
  const form = useForm<OnboardingFormValues>({
    resolver: zodResolver(schema),
    defaultValues: getStepDefaults(activeStep ?? onboardingSteps[0]),
    mode: "onTouched",
  });
  const selectedStateId = form.watch("state_id");
  const hasSelectedState =
    typeof selectedStateId === "number" && selectedStateId > 0;
  const lgaQuery = useGetLocalGovernmentAreasQuery(selectedStateId ?? 0, {
    skip:
      !authHydrated ||
      !accessToken ||
      activeStep !== "personal_address" ||
      !hasSelectedState,
  });
  const resetForm = form.reset;

  useEffect(() => {
    if (!activeStep || !stepQuery.currentData) {
      return;
    }
    resetForm({
      ...getStepDefaults(activeStep),
      ...(stepQuery.currentData.data ?? {}),
    });
  }, [activeStep, resetForm, stepQuery.currentData]);

  const signOut = () => {
    window.localStorage.removeItem(ACCESS_TOKEN_STORAGE_KEY);
    clearAuthenticatedCookie();
    dispatch(clearAccessToken());
    dispatch(baseApi.util.resetApiState());
    setIsSubmitted(false);
  };

  const onSave: SubmitHandler<OnboardingFormValues> = async (values) => {
    if (!activeStep) {
      return;
    }
    setActionError(null);
    const payload = Object.fromEntries(
      Object.entries(values)
        .filter(([key, value]) => key !== "state_id" && value !== undefined)
        .map(([key, value]) => [key, value === "" ? null : value]),
    );

    try {
      const updatedState = await saveStep({
        step: activeStep,
        data: payload,
      }).unwrap();
      dispatch(
        onboardingApi.util.updateQueryData(
          "getOnboardingState",
          undefined,
          () => updatedState,
        ),
      );
    } catch (error: unknown) {
      setActionError(getErrorMessage(error));
    }
  };

  const handlePrevious = async () => {
    setActionError(null);
    try {
      const updatedState = await goPrevious().unwrap();
      dispatch(
        onboardingApi.util.updateQueryData(
          "getOnboardingState",
          undefined,
          () => updatedState,
        ),
      );
    } catch (error: unknown) {
      setActionError(getErrorMessage(error));
    }
  };

  const handleFinalSubmit = async () => {
    setActionError(null);
    try {
      await submitOnboarding().unwrap();
      setIsSubmitted(true);
      await stateQuery.refetch();
    } catch (error: unknown) {
      setActionError(getErrorMessage(error));
    }
  };

  const handleStartEditing = async () => {
    setActionError(null);
    try {
      const updatedState = await startEditing().unwrap();
      dispatch(
        onboardingApi.util.updateQueryData(
          "getOnboardingState",
          undefined,
          () => updatedState,
        ),
      );
      setIsSubmitted(false);
    } catch (error: unknown) {
      setActionError(getErrorMessage(error));
    }
  };

  if (!authHydrated) {
    return <LoadingPanel message="Preparing your secure session..." />;
  }

  if (!accessToken) {
    return <LoginForm />;
  }

  if (stateQuery.isLoading) {
    return <LoadingPanel message="Loading your onboarding progress..." />;
  }

  if (stateQuery.error) {
    return (
      <section className="mx-auto w-full max-w-xl space-y-4 rounded-2xl border bg-card p-6 shadow-sm">
        <h1 className="text-xl font-semibold">Could not load onboarding</h1>
        <Alert>{getErrorMessage(stateQuery.error)}</Alert>
        <div className="flex gap-3">
          <Button onClick={() => void stateQuery.refetch()}>Try again</Button>
          <Button variant="outline" onClick={signOut}>
            Sign out
          </Button>
        </div>
      </section>
    );
  }

  const state = stateQuery.currentData;
  if (!state) {
    return <LoadingPanel message="Loading your onboarding progress..." />;
  }

  if (state.is_complete || isSubmitted) {
    return (
      <section className="mx-auto w-full max-w-xl space-y-4 rounded-2xl border bg-card p-8 text-center shadow-sm">
        <div className="mx-auto grid size-14 place-items-center rounded-full bg-primary/10 text-2xl text-primary">
          ✓
        </div>
        <h1 className="text-2xl font-semibold">You&apos;re all set</h1>
        <p className="text-sm text-muted-foreground">
          Your Space Padi profile onboarding is complete.
        </p>
        {actionError && <Alert>{actionError}</Alert>}
        <div className="flex flex-col justify-center gap-3 sm:flex-row">
          <Button
            variant="outline"
            onClick={() => void handleStartEditing()}
            disabled={startEditingResult.isLoading}
          >
            {startEditingResult.isLoading
              ? "Opening profile..."
              : "Edit your profile"}
          </Button>
          <Button asChild>
            <Link href="/dashboard">Go to Dashboard</Link>
          </Button>
        </div>
      </section>
    );
  }

  if (state.current_step === "ready_to_submit") {
    return (
      <section className="mx-auto w-full max-w-xl space-y-6 rounded-2xl border bg-card p-6 shadow-sm sm:p-8">
        <div>
          <p className="text-sm font-medium text-primary">Final step</p>
          <h1 className="mt-2 text-2xl font-semibold">Review and submit</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Your information has been saved. Submit to finish setting up your
            profile.
          </p>
        </div>
        <ol className="space-y-3">
          {state.required_steps.map((step) => (
            <li
              key={step}
              className="flex items-center gap-3 rounded-lg bg-muted/50 px-4 py-3 text-sm"
            >
              <span className="grid size-6 place-items-center rounded-full bg-primary/10 text-primary">
                ✓
              </span>
              {isOnboardingStep(step) ? onboardingStepTitles[step] : step}
            </li>
          ))}
        </ol>
        {actionError && <Alert>{actionError}</Alert>}
        <div className="flex flex-col-reverse justify-between gap-3 sm:flex-row">
          <Button
            variant="outline"
            onClick={() => void handlePrevious()}
            disabled={previousResult.isLoading || submitResult.isLoading}
          >
            Previous
          </Button>
          <Button
            onClick={() => void handleFinalSubmit()}
            disabled={submitResult.isLoading}
          >
            {submitResult.isLoading ? "Submitting..." : "Submit profile"}
          </Button>
        </div>
      </section>
    );
  }

  if (!activeStep) {
    return (
      <section className="mx-auto w-full max-w-xl space-y-4 rounded-2xl border bg-card p-6 shadow-sm">
        <h1 className="text-xl font-semibold">Onboarding progress unavailable</h1>
        <p className="text-sm text-muted-foreground">
          The API returned an unknown onboarding stage. Refresh the page or sign
          in again.
        </p>
        <Button variant="outline" onClick={signOut}>
          Sign out
        </Button>
      </section>
    );
  }

  const stepIndex = state.required_steps.indexOf(activeStep);
  const fields = onboardingFields[activeStep].map((field) => {
    if (field.name === "state_id") {
      return {
        ...field,
        options: (statesQuery.currentData ?? []).map((state) => ({
          label: state.name,
          value: String(state.id),
        })),
      };
    }
    if (field.name === "lga_id") {
      return {
        ...field,
        options: (lgaQuery.currentData ?? []).map((lga) => ({
          label: lga.name,
          value: String(lga.id),
        })),
      };
    }
    return field;
  });
  const fieldErrors = form.formState.errors;

  return (
    <section className="mx-auto w-full max-w-3xl rounded-2xl border bg-card shadow-sm">
      <header className="border-b px-6 py-6 sm:px-8">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm font-medium text-primary">
              Profile onboarding
            </p>
            <h1 className="mt-2 text-2xl font-semibold tracking-tight">
              {onboardingStepTitles[activeStep]}
            </h1>
            <p className="mt-2 text-sm text-muted-foreground">
              Your answers are saved as you continue. You can return to
              previous stages and update them.
            </p>
          </div>
          <Button
            variant="ghost"
            size="sm"
            onClick={signOut}
            aria-label="Sign out"
          >
            Sign out
          </Button>
        </div>

        <div className="mt-6">
          <div className="mb-2 flex justify-between text-xs text-muted-foreground">
            <span>
              Stage {Math.max(stepIndex + 1, 1)} of {state.required_steps.length}
            </span>
            <span>
              {Math.round(
                (state.completed_steps.length / state.required_steps.length) *
                  100,
              )}
              % saved
            </span>
          </div>
          <div
            className="h-2 overflow-hidden rounded-full bg-muted"
            role="progressbar"
            aria-valuemin={0}
            aria-valuemax={state.required_steps.length}
            aria-valuenow={Math.max(stepIndex, 0)}
            aria-label="Onboarding progress"
          >
            <div
              className="h-full rounded-full bg-green-500 transition-all"
              style={{
                width: `${Math.min(
                  (state.completed_steps.length / state.required_steps.length) *
                    100,
                  100,
                )}%`,
              }}
            />
          </div>
        </div>
      </header>

      <form
        className="space-y-6 px-6 py-6 sm:px-8"
        onSubmit={form.handleSubmit(onSave)}
        noValidate
      >
        {stepQuery.isLoading ? (
          <StepFieldsSkeleton fields={fields} />
        ) : stepQuery.error ? (
          <Alert>{getErrorMessage(stepQuery.error)}</Alert>
        ) : activeStep === "personal_address" && statesQuery.isError ? (
          <Alert>
            {`Could not load states: ${getErrorMessage(statesQuery.error)}`}
          </Alert>
        ) : activeStep === "personal_address" && lgaQuery.isError ? (
          <Alert>
            {`Could not load local government areas: ${getErrorMessage(lgaQuery.error)}`}
          </Alert>
        ) : (
          <div className="grid gap-5 sm:grid-cols-2">
            {fields.map((field) => {
              const error = fieldErrors[field.name]?.message;
              const errorText = typeof error === "string" ? error : undefined;
              return (
                <div
                  key={field.name}
                  className={
                    field.type === "textarea" ||
                    field.type === "checkbox" ||
                    field.name === "lga_id"
                      ? "sm:col-span-2"
                      : undefined
                  }
                >
                  <StageField
                    field={field}
                    register={form.register}
                    error={errorText}
                    loading={
                      (field.name === "state_id" && statesQuery.isLoading) ||
                      (field.name === "lga_id" && lgaQuery.isLoading)
                    }
                    disabled={
                      field.name === "lga_id" &&
                      (!hasSelectedState || lgaQuery.isFetching)
                    }
                    emptyOptionLabel={
                      field.name === "lga_id"
                        ? getLgaPlaceholder(
                            hasSelectedState,
                            lgaQuery.isFetching,
                          )
                        : undefined
                    }
                    onStateChange={() =>
                      form.setValue("lga_id", undefined, {
                        shouldDirty: true,
                        shouldValidate: true,
                      })
                    }
                  />
                </div>
              );
            })}
          </div>
        )}

        {actionError && <Alert>{actionError}</Alert>}

        <div className="flex flex-col-reverse justify-between gap-3 border-t pt-5 sm:flex-row">
          <Button
            type="button"
            variant="outline"
            onClick={() => void handlePrevious()}
            disabled={
              stepIndex <= 0 ||
              previousResult.isLoading ||
              saveStepResult.isLoading
            }
          >
            Previous
          </Button>
          <Button
            type="submit"
            disabled={
              saveStepResult.isLoading ||
              stepQuery.isLoading ||
              (activeStep === "personal_address" && lgaQuery.isError)
            }
          >
            {saveStepResult.isLoading ? "Saving..." : "Save and continue"}
          </Button>
        </div>
      </form>
    </section>
  );
}

function LoadingPanel({ message }: { message: string }) {
  return (
    <div
      className="mx-auto w-full max-w-3xl space-y-5 rounded-2xl border bg-card p-6 shadow-sm sm:p-8"
      role="status"
      aria-busy="true"
      aria-label={message}
    >
      <div className="space-y-3">
        <Skeleton className="h-4 w-36" />
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-4 w-full max-w-lg" />
      </div>
      <Skeleton className="h-2 w-full rounded-full" />
      <div className="grid gap-5 sm:grid-cols-2">
        <Skeleton className="h-16 w-full" />
        <Skeleton className="h-16 w-full" />
        <Skeleton className="h-16 w-full sm:col-span-2" />
        <Skeleton className="h-16 w-full" />
      </div>
      <div className="flex justify-between border-t pt-5">
        <Skeleton className="h-9 w-24 rounded-lg" />
        <Skeleton className="h-9 w-36 rounded-lg" />
      </div>
    </div>
  );
}

function StepFieldsSkeleton({ fields }: { fields: OnboardingField[] }) {
  return (
    <div role="status" aria-busy="true">
      <span className="sr-only">Loading saved answers</span>
      <div className="grid gap-5 sm:grid-cols-2">
        {fields.map((field) => (
          <div
            key={field.name}
            className={
              field.type === "textarea" ||
              field.type === "checkbox" ||
              field.name === "lga_id"
                ? "space-y-2 sm:col-span-2"
                : "space-y-2"
            }
          >
            <Skeleton className="h-4 w-28" />
            <Skeleton
              className={`w-full ${
                field.type === "textarea" ? "h-24" : "h-11"
              }`}
            />
          </div>
        ))}
      </div>
    </div>
  );
}
