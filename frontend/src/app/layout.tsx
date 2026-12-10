import type { Metadata } from "next";
import { ServiceWorkerRegistration } from "@/components/service-worker-registration";
import { Providers } from "@/components/providers";
import "./globals.css";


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

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className="h-full antialiased"
    >
      <body className="min-h-full flex flex-col">
        <Providers>
          {children}
          <ServiceWorkerRegistration />
        </Providers>
      </body>
    </html>
  );
}
