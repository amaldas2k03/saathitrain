import type { Metadata, Viewport } from "next";
import { Mukta } from "next/font/google";
import { Footer, Header } from "@/components/Header";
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
  title: "SaathiTrain",
  description: "Training and practice for community mental-health workers (demo).",
};

export const viewport: Viewport = { themeColor: "#0f766e" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${mukta.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col font-sans text-[17px]">
        <I18nProvider>
          <AuthProvider>
            <Header />
            <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8">{children}</main>
            <Footer />
            <ServiceWorker />
          </AuthProvider>
        </I18nProvider>
      </body>
    </html>
  );
}
