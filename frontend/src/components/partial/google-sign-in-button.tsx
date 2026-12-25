"use client";

import { signIn } from "next-auth/react";

import { Button } from "@/components/ui/button";

export function GoogleSignInButton() {
  return (
    <Button
      type="button"
      variant="outline"
      className="h-11 w-full"
      onClick={() => void signIn("google", { callbackUrl: "/dashboard" })}
    >
      <span aria-hidden="true" className="font-bold text-base text-blue-600">
        G
      </span>
      Continue with Google
    </Button>
  );
}
