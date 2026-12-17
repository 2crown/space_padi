"use client";
import { useRegisterMutation } from "@/lib/store/auth-api";
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import {
  useForm,
  type SubmitHandler,
} from "react-hook-form";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { setAuthenticatedCookie } from "@/lib/auth-cookie";

import {
  ACCESS_TOKEN_STORAGE_KEY,
  setAccessToken,
} from "@/lib/store/auth-slice";
import { useAppDispatch } from "@/lib/store/hooks";


const registerSchema = z.object({
  first_name: z.string().min(1, "First name is required."),
  middle_name: z.string(),
  last_name: z.string().min(1, "Last name is required."),
  email: z.email("Enter a valid email address."),
  password: z.string().min(8, "Password must be at least 8 characters."),
  password_confirmation: z
    .string()
    .min(8, "Password confirmation must be at least 8 characters"),
});
type RegisterValues = z.infer<typeof registerSchema>;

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
const RegisterForm = () => {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const [register, registerResult] = useRegisterMutation();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const {
    formState: { errors, isSubmitting },
    handleSubmit,
    register: hookRegister,
  } = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      first_name: "",
      middle_name: "",
      last_name: "",
      email: "",
      password: "",
      password_confirmation: "",
    },
  });


  const onSubmit: SubmitHandler<RegisterValues> = async (payload) => {
    setErrorMessage(null);
    try {
      const response = await register(payload).unwrap();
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
    <section className="mx-auto w-full max-w-2xl rounded-2xl border bg-card p-6 shadow-sm sm:p-8 ">
      <div className="mb-6">
        <Link href={"/"} className="text-sm font-medium text-primary">Space Padi</Link>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight">
          Register to continue
        </h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Registering will link you with people and spaces.
        </p>
      </div>

      <form className="space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
        <div className="grid grid-cols-1 md:grid-cols-2 space-y-4 gap-4">
          <div className="space-y-2">
            <label htmlFor="middle_name" className="text-sm font-medium">
              First Name <span className="text-destructive">*</span>
            </label>
            <input
              id="first_name"
              type="text"
              {...hookRegister("first_name")}
              aria-invalid={Boolean(errors.first_name)}
              className="h-11 w-full rounded-lg border bg-background text-sm outline focus-visible:ring-2 focus-visible:ring-ring"
            />
            {errors.first_name?.message && (
              <p className="text-sm text-destructive">
                {errors.first_name.message}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <label htmlFor="first_name" className="text-sm font-medium">
              Middle Name
            </label>
            <input
              id="middle_name"
              type="text"
              {...hookRegister("middle_name")}
              aria-invalid={Boolean(errors.middle_name)}
              className="h-11 w-full rounded-lg border bg-background text-sm outline focus-visible:ring-2 focus-visible:ring-ring"
            />
            {errors.middle_name?.message && (
              <p className="text-sm text-destructive">
                {errors.middle_name.message}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <label htmlFor="last_name" className="text-sm font-medium">
              Last Name <span className="text-destructive">*</span>
            </label>
            <input
              id="last_name"
              type="text"
              {...hookRegister("last_name")}
              aria-invalid={Boolean(errors.last_name)}
              className="h-11 w-full rounded-lg border bg-background text-sm outline focus-visible:ring-2 focus-visible:ring-ring"
            />
            {errors.last_name?.message && (
              <p className="text-sm text-destructive">
                {errors.last_name.message}
              </p>
            )}
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="login-email">
              Email <span className="text-destructive">*</span>
            </label>
            <input
              id="login-email"
              autoComplete="email"
              type="email"
              {...hookRegister("email")}
              aria-invalid={Boolean(errors.email)}
              className="h-11 w-full rounded-lg border bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
            />
            {errors.email?.message && (
              <p className="text-sm text-destructive">{errors.email.message}</p>
            )}
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="register-password">
              Password <span className="text-destructive">*</span>
            </label>
            <input
              id="register-password"
              autoComplete="new-password"
              type="password"
              {...hookRegister("password")}
              aria-invalid={Boolean(errors.password)}
              className="h-11 w-full rounded-lg border bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
            />
            {errors.password?.message && (
              <p className="text-sm text-destructive">
                {errors.password.message}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium" htmlFor="password-confirmation">
              Password Confirmation <span className="text-destructive">*</span>
            </label>
            <input
              id="password-confirmation"
              autoComplete="new-password"
              type="password"
              {...hookRegister("password_confirmation")}
              aria-invalid={Boolean(errors.password_confirmation)}
              className="h-11 w-full rounded-lg border bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
            />
            {errors.password_confirmation?.message && (
              <p className="text-sm text-destructive">
                {errors.password_confirmation.message}
              </p>
            )}
          </div>
          {errorMessage && <Alert>{errorMessage}</Alert>}
        </div>

        <Button
          className="h-11 w-full"
          type="submit"
          disabled={isSubmitting || registerResult.isLoading}
        >
          {isSubmitting || registerResult.isLoading ? "Registering..." : "Create account"}
        </Button>
      </form>
      <div className="text-base mt-4">
        Already have an account? <Link href={"/onboarding"}><Button variant={"link"} className="text-blue-500">Login</Button></Link>
      </div>
    </section>
  );
};

export default RegisterForm;
