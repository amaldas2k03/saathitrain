"use client";

import { useLocale, useTranslations } from "next-intl";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import { setLocale } from "@/lib/i18n";
import type { Role } from "@/lib/types";

type NavKey = "learn" | "practice" | "progress" | "dashboard" | "courses" | "usage";

const NAV: Record<Role, [string, NavKey][]> = {
  trainee: [
    ["/learn", "learn"],
    ["/practice", "practice"],
    ["/progress", "progress"],
  ],
  supervisor: [
    ["/supervisor", "dashboard"],
    ["/learn", "courses"],
  ],
  admin: [
    ["/supervisor", "dashboard"],
    ["/admin/usage", "usage"],
    ["/learn", "courses"],
  ],
};

export function Header() {
  const { user, logout } = useAuth();
  const router = useRouter();
  const t = useTranslations("nav");
  const tRole = useTranslations("roles");
  const locale = useLocale();

  return (
    <header className="border-b border-stone-200 bg-white/80 backdrop-blur">
      <nav className="mx-auto flex max-w-4xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link href="/" className="text-xl font-bold text-teal-800">
          Saathi<span className="text-amber-500">Train</span>
        </Link>
        {user &&
          NAV[user.role].map(([href, key]) => (
            <Link key={href} href={href} className="text-stone-700 hover:text-teal-800">
              {t(key)}
            </Link>
          ))}
        <div className="ml-auto flex items-center gap-3 text-sm">
          <button
            className="btn-ghost py-1"
            lang={locale === "en" ? "hi" : "en"}
            onClick={() => setLocale(locale === "en" ? "hi" : "en")}
          >
            {t("switchLanguage")}
          </button>
          {user ? (
            <>
              <span className="hidden text-stone-600 sm:inline">
                {user.full_name} · {tRole(user.role)}
              </span>
              <button
                className="btn-ghost py-1"
                onClick={() => {
                  logout();
                  router.push("/login");
                }}
              >
                {t("logOut")}
              </button>
            </>
          ) : (
            <Link href="/login" className="btn-primary py-1">
              {t("logIn")}
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
}

export function Footer() {
  const t = useTranslations();
  return <footer className="px-4 py-6 text-center text-sm text-stone-500">{t("footer")}</footer>;
}
