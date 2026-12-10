"use client";

import { useLocale, useTranslations } from "next-intl";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import { setLocale } from "@/lib/i18n";
import type { Role } from "@/lib/types";
import { ICONS, Icon } from "./ui";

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

const TAB_ICONS: Partial<Record<NavKey, string>> = {
  learn: ICONS.book,
  practice: ICONS.chat,
  progress: ICONS.chart,
};

const isActive = (path: string, href: string) => path === href || path.startsWith(`${href}/`);

export function Header() {
  const { user, logout } = useAuth();
  const router = useRouter();
  const path = usePathname();
  const t = useTranslations("nav");
  const tRole = useTranslations("roles");
  const locale = useLocale();
  const pill = "inline-flex min-h-11 items-center rounded-full border border-border-strong bg-surface px-4 text-sm font-medium";

  return (
    <header className="border-b border-border bg-surface">
      <nav className="mx-auto flex max-w-4xl flex-wrap items-center gap-2 px-4 py-2 sm:flex-nowrap sm:gap-6">
        <Link href="/" className="mr-auto text-xl font-bold text-accent sm:mr-0">
          Echo<span className="text-text">Care</span>
        </Link>
        {user && (
          // Trainees get the bottom tab bar on phones; staff keep the top links.
          <ul
            className={`gap-1 sm:order-none sm:w-auto ${user.role === "trainee" ? "hidden sm:flex" : "order-last flex w-full"}`}
          >
            {NAV[user.role].map(([href, key]) => (
              <li key={href}>
                <Link
                  href={href}
                  aria-current={isActive(path, href) ? "page" : undefined}
                  className={`inline-flex min-h-11 items-center rounded-full px-3 font-medium ${
                    isActive(path, href) ? "bg-accent-soft text-accent" : "text-text-muted hover:text-text"
                  }`}
                >
                  {t(key)}
                </Link>
              </li>
            ))}
          </ul>
        )}
        <div className="flex items-center gap-2 sm:ml-auto sm:gap-3">
          <button
            className={pill}
            lang={locale === "en" ? "hi" : "en"}
            onClick={() => setLocale(locale === "en" ? "hi" : "en")}
          >
            {t("switchLanguage")}
          </button>
          {user ? (
            <>
              <span className="hidden text-sm text-text-muted md:inline">
                {user.full_name} · {tRole(user.role)}
              </span>
              <button
                className={`${pill} text-accent`}
                onClick={() => {
                  logout();
                  router.push("/login");
                }}
              >
                {t("logOut")}
              </button>
            </>
          ) : (
            <Link href="/login" className="btn-primary min-h-11 py-1">
              {t("logIn")}
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
}

/** Trainee navigation at thumb reach on phones. Hidden in a live chat, where the composer owns the bottom edge. */
export function TabBar() {
  const { user } = useAuth();
  const path = usePathname();
  const t = useTranslations("nav");
  if (user?.role !== "trainee" || /^\/practice\/[^/]+/.test(path)) return null;
  return (
    <>
      <div className="h-20 sm:hidden" aria-hidden />
      <nav className="fixed inset-x-0 bottom-0 z-10 border-t border-border bg-surface px-2 py-2 sm:hidden">
        <ul className="flex">
          {NAV.trainee.map(([href, key]) => {
            const on = isActive(path, href);
            return (
              <li key={href} className="flex-1">
                <Link
                  href={href}
                  aria-current={on ? "page" : undefined}
                  className={`flex min-h-13 flex-col items-center justify-center gap-1 text-sm font-medium ${
                    on ? "text-accent" : "text-text-muted"
                  }`}
                >
                  <span className={`rounded-full px-4 py-1 ${on ? "bg-accent-soft" : ""}`}>
                    <Icon d={TAB_ICONS[key]!} size={20} />
                  </span>
                  {t(key)}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </>
  );
}

export function Footer() {
  const t = useTranslations();
  return <footer className="px-4 py-6 text-center text-sm text-text-muted">{t("footer")}</footer>;
}
