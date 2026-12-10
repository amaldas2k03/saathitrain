import type { Metadata, Viewport } from "next";
import { Mukta } from "next/font/google";
import { Suspense } from "react";
import { Footer, Header, TabBar } from "@/components/Header";
import { ServiceWorker } from "@/components/ServiceWorker";
import { AuthProvider } from "@/lib/auth";
import { I18nProvider } from "@/lib/i18n";
import "./globals.css";

// Mukta covers both Latin and Devanagari, so English and Hindi share one typeface.
const mukta = Mukta({
  variable: "--font-mukta",
  subsets: ["latin", "devanagari"],
  weight: ["400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "EchoCare",
  description: "Training and practice for community mental-health workers (demo).",
};

export const viewport: Viewport = { themeColor: "#0f766e" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${mukta.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col font-sans text-[17px]">
        <I18nProvider>
          <AuthProvider>
            {/* Header and TabBar read the URL (active link), which must stream in after prerender. */}
            <Suspense fallback={<div className="h-15 border-b border-border bg-surface" />}>
              <Header />
            </Suspense>
            <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8">{children}</main>
            <Footer />
            <Suspense>
              <TabBar />
            </Suspense>
            <ServiceWorker />
          </AuthProvider>
        </I18nProvider>
      </body>
    </html>
  );
}
