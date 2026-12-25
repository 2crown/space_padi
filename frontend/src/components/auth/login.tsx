"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm, type SubmitHandler } from "react-hook-form";
import { z } from "zod";

import { GoogleSignInButton } from "@/components/partial/google-sign-in-button";
import { Button } from "@/components/ui/button";
import { setAuthenticatedCookie } from "@/lib/auth-cookie";
import { useLoginMutation } from "@/lib/store/auth-api";
import {
  ACCESS_TOKEN_STORAGE_KEY,
  setAccessToken,
} from "@/lib/store/auth-slice";

import getErrorMessage from "@/lib/utility/form_error_handler";
import Alert from "@/lib/utility/alert";
import loginSchema from "@/lib/utility/form_schemas/loginSchema";

import {
  Form,
  FormItem,
  FormControl,
  FormDescription,
  FormMessage,
  FormField,
} from "@/components/ui/form";

import { useAppDispatch } from "@/lib/store/hooks";
import { CustomInput } from "../partial/CustomInput";

type LoginValues = z.infer<typeof loginSchema>;

const LoginForm = () => {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const [login, loginResult] = useLoginMutation();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const form = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const { errors, isSubmitting } = form.formState;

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
        <Link href={"/"} className="text-sm font-medium text-primary">
          Space Padi
        </Link>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight">
          Login to continue
        </h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Use the account you registered with to save your profile stages.
        </p>
      </div>
      <Form {...form}>
        <form
          className="space-y-5"
          onSubmit={form.handleSubmit(onSubmit)}
          noValidate
        >
          <div className="">
            <FormField
              control={form.control}
              name="email"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="Email"
                      required={true}
                      type="email"
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-600"
                    />
                  </FormControl>
                </FormItem>
              )}
            />
            {errors.email?.message && (
              <p className="text-sm text-destructive">{errors.email.message}</p>
            )}
          </div>
          <div className="">
            <FormField
              control={form.control}
              name="password"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="Password"
                      required={true}
                      type="password"
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-600"
                    />
                  </FormControl>
                </FormItem>
              )}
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
            disabled={loginResult.isLoading}
          >
            {loginResult.isLoading ? "Signing in..." : "Sign in"}
          </Button>
        </form>
      </Form>
      <div className="relative my-5">
        <div className="absolute inset-0 flex items-center">
          <span className="w-full border-t" />
        </div>
        <span className="relative mx-auto block w-fit bg-card px-3 text-xs text-muted-foreground">
          or
        </span>
      </div>
      <GoogleSignInButton />
      <p className="mt-4 text-base">
        Haven&apos;t registered?{" "}
        <Link href={"/register"}>
          <Button variant={"link"} className="text-blue-700">
            Register now
          </Button>
        </Link>
      </p>
    </section>
  );
};

export default LoginForm;
