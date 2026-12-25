"use client";
import { useRegisterMutation } from "@/lib/store/auth-api";
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { useForm, type SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { setAuthenticatedCookie } from "@/lib/auth-cookie";

import {
  ACCESS_TOKEN_STORAGE_KEY,
  setAccessToken,
} from "@/lib/store/auth-slice";
import { useAppDispatch } from "@/lib/store/hooks";

import {
  Form,
  FormItem,
  FormDescription,
  FormControl,
  FormField,
} from "@/components/ui/form";

import getErrorMessage from "@/lib/utility/form_error_handler";
import Alert from "@/lib/utility/alert";
import registerSchema from "@/lib/utility/form_schemas/registerSchema";
import { GoogleSignInButton } from "../partial/google-sign-in-button";
import { CustomInput } from "../partial/CustomInput";

type RegisterValues = z.infer<typeof registerSchema>;

const RegisterForm = () => {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const [register, registerResult] = useRegisterMutation();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const form = useForm<RegisterValues>({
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
  const { errors, isSubmitting } = form.formState;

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
        <Link href={"/"} className="text-sm font-medium text-primary">
          Space Padi
        </Link>
        <h1 className="text-2xl font-semibold tracking-tight">
          Create an account to continue
        </h1>
      </div>
      <Form {...form}>
        <FormDescription className="mb-4">
          Creating an account will link you with multiple people and spaces.
        </FormDescription>
        <form
          className="grid gap-4"
          onSubmit={form.handleSubmit(onSubmit)}
          noValidate
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-2">
            <FormField
              control={form.control}
              name="first_name"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="First Name"
                      required={true}
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-600"
                    />
                  </FormControl>
                </FormItem>
              )}
            />
            {errors.first_name?.message && (
              <p className="text-sm text-destructive">
                {errors.first_name.message}
              </p>
            )}
          </div>
          <div className="space-y-2">
            <FormField
              control={form.control}
              name="middle_name"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="Middle Name"
                      required={false}
                      type="text"
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-600"
                    />
                  </FormControl>
                </FormItem>
              )}
            />
            {errors.middle_name?.message && (
              <p className="text-sm text-destructive">
                {errors.middle_name.message}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <FormField
              control={form.control}
              name="last_name"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="Last Name"
                      required={true}
                      type="text"
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-600"
                    />
                  </FormControl>
                </FormItem>
              )}
            />
            {errors.last_name?.message && (
              <p className="text-sm text-destructive">
                {errors.last_name.message}
              </p>
            )}
          </div>
          <div className="space-y-2">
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

          <div className="space-y-2">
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

          <div className="space-y-2">
            <div>
              <FormField
                control={form.control}
                name="password_confirmation"
                render={({ field }) => (
                  <FormItem>
                    <FormControl>
                      <CustomInput
                        type="password"
                        label="Confirm Password"
                        errors={errorMessage ? { message: errorMessage } : {}}
                        required={true}
                        {...field}
                        labelStyle="text-gray-600"
                      />
                    </FormControl>
                  </FormItem>
                )}
              ></FormField>
              {errors.password_confirmation?.message && (
                <p className="text-sm text-destructive">
                  {errors.password_confirmation.message}
                </p>
              )}
            </div>
            
          </div>
          </div>
          {errorMessage && <Alert>{errorMessage}</Alert>}
          <div className="w-full flex items-center">
            <Button
              className="h-11 w-full"
              type="submit"
              disabled={isSubmitting || registerResult.isLoading}
            >
              {isSubmitting || registerResult.isLoading
                ? "Registering..."
                : "Create account"}
            </Button>
          </div>
        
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
      <div className="text-base mt-4">
        Already have an account?{" "}
        <Link href={"/login"}>
          <Button variant={"link"} className="text-blue-500">
            Login
          </Button>
        </Link>
      </div>
    </section>
  );
};

export default RegisterForm;
function hookRegister(
  arg0: string,
): import("react").JSX.IntrinsicAttributes &
  import("react").ClassAttributes<HTMLInputElement> &
  import("react").InputHTMLAttributes<HTMLInputElement> {
  throw new Error("Function not implemented.");
}
