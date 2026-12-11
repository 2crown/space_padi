import type { Metadata } from "next";
import Script from "next/script";
import { type ReactNode, Suspense } from "react";
import { ServiceWorkerRegistration } from "@/components/service-worker-registration";
import { Providers } from "@/components/providers";
import "./globals.css";

const unregisterDevelopmentServiceWorker = `
  if ("serviceWorker" in navigator) {
    const reloadKey = "space-padi-dev-sw-reloaded";
    navigator.serviceWorker.getRegistrations().then(async (registrations) => {
      const appScope = new URL("/", window.location.origin).href;
      const appRegistrations = registrations.filter(
        (registration) => registration.scope === appScope,
      );

      if (appRegistrations.length === 0) {
        window.sessionStorage.removeItem(reloadKey);
        return;
      }

      const unregistered = await Promise.all(
        appRegistrations.map((registration) => registration.unregister()),
      );

      if (
        unregistered.some(Boolean) &&
        navigator.serviceWorker.controller &&
        !window.sessionStorage.getItem(reloadKey)
      ) {
        window.sessionStorage.setItem(reloadKey, "true");
        window.location.reload();
      }
    }).catch((error) => {
      console.error("Development service worker cleanup failed:", error);
    });
  }
`;

export const metadata: Metadata = {
  applicationName: "Space Padi",
  title: "Space Padi",
  description: "Space Padi",
  manifest: "/manifest.webmanifest",
  appleWebApp: {
    capable: true,
    title: "Space Padi",
    statusBarStyle: "default",
  },
  icons: {
    icon: "/icon.svg",
    apple: "/icon.svg",
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        {process.env.NODE_ENV !== "production" && (
          <Script
            id="unregister-development-service-worker"
            strategy="beforeInteractive"
          >
            {unregisterDevelopmentServiceWorker}
          </Script>
        )}
        {process.env.NODE_ENV === "production" && <ServiceWorkerRegistration />}
        <Suspense fallback={<main className="min-h-full flex-1 bg-muted/30" />}>
          <Providers>{children}</Providers>
        </Suspense>
      </body>
    </html>
  );
}
