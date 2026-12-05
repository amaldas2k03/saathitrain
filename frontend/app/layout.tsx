import type { Metadata } from "next";
import { Mukta } from "next/font/google";
import { Header } from "@/components/Header";
import { AuthProvider } from "@/lib/auth";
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

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${mukta.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col font-sans text-[17px]">
        <AuthProvider>
          <Header />
          <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8">{children}</main>
          <footer className="px-4 py-6 text-center text-sm text-stone-500">
            Training simulator only. Not a clinical tool. All data is synthetic.
          </footer>
        </AuthProvider>
      </body>
    </html>
  );
}
