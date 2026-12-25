import NextAuth from "next-auth";
import Google from "next-auth/providers/google";
import { NextResponse } from "next/server";

interface GoogleLoginResponse {
  access_token: string;
}

const apiBaseUrl =
  process.env.NEXT_PUBLIC_FASTAPI_BASE_URL ?? "http://localhost:8000";

export const { handlers, auth, signIn, signOut } = NextAuth({
  providers: [Google],
  secret: process.env.AUTH_SECRET,
  trustHost: true,
  session: { strategy: "jwt" },
  pages: { signIn: "/login" },
  callbacks: {
    async jwt({ token, account }) {
      if (account?.provider === "google") {
        if (!account.id_token) {
          throw new Error("Google did not return an ID token.");
        }

        const response = await fetch(
          `${apiBaseUrl.replace(/\/$/, "")}/api/auth/google`,
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id_token: account.id_token }),
            cache: "no-store",
          },
        );
        if (!response.ok) {
          throw new Error(
            `Google authentication failed with status ${response.status}.`,
          );
        }

        const login = (await response.json()) as GoogleLoginResponse;
        if (!login.access_token) {
          throw new Error(
            "Google authentication did not return an access token.",
          );
        }
        token.accessToken = login.access_token;
      }

      return token;
    },
    async session({ session, token }) {
      if (typeof token.accessToken === "string") {
        session.accessToken = token.accessToken;
      }
      return session;
    },
    authorized({ auth, request }) {
      const isAuthenticated =
        Boolean(auth?.user) ||
        request.cookies.get("space-padi-authenticated")?.value === "1";
      const pathname = request.nextUrl.pathname;
      const isDashboardRoute =
        pathname === "/dashboard" || pathname.startsWith("/dashboard/");

      if (isAuthenticated && !isDashboardRoute) {
        return NextResponse.redirect(new URL("/dashboard", request.url));
      }

      return isDashboardRoute ? isAuthenticated : true;
    },
  },
});
