"use client";

import { useState, type ReactNode } from "react";
import { Provider } from "react-redux";
import { SessionProvider } from "next-auth/react";

import { AuthSessionBridge } from "@/lib/auth-session-bridge";
import { makeStore, type AppStore } from "@/lib/store/store";

export function Providers({ children }: { children: ReactNode }) {
  const [store] = useState<AppStore>(() => makeStore());

  return (
    <SessionProvider>
      <Provider store={store}>
        <AuthSessionBridge />
        {children}
      </Provider>
    </SessionProvider>
  );
}
