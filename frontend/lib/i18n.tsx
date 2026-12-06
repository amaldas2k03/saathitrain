"use client";

import { NextIntlClientProvider, useLocale } from "next-intl";
import { useEffect, useSyncExternalStore, type ReactNode } from "react";
import en from "@/messages/en.json";
import hi from "@/messages/hi.json";
import { pick, type Locale } from "./l10n";
import type { L10n } from "./types";

// Locale lives in the browser (no /en, /hi routes) so URLs and the offline cache stay the same.
const KEY = "saathi_locale";
const MESSAGES = { en, hi };
const listeners = new Set<() => void>();

function readLocale(): Locale {
  try {
    return localStorage.getItem(KEY) === "hi" ? "hi" : "en";
  } catch {
    return "en";
  }
}

export function setLocale(locale: Locale) {
  try {
    localStorage.setItem(KEY, locale);
  } catch {
    // storage blocked: the switch still applies for this page view
  }
  listeners.forEach((l) => l());
}

function subscribe(cb: () => void) {
  listeners.add(cb);
  window.addEventListener("storage", cb);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", cb);
  };
}

export function I18nProvider({ children }: { children: ReactNode }) {
  // Server snapshot is "en" so prerendered HTML hydrates cleanly before the saved choice applies.
  const locale = useSyncExternalStore(subscribe, readLocale, () => "en" as Locale);
  useEffect(() => {
    document.documentElement.lang = locale;
  }, [locale]);

  return (
    <NextIntlClientProvider locale={locale} messages={MESSAGES[locale]} timeZone="Asia/Kolkata">
      {children}
    </NextIntlClientProvider>
  );
}

/** Pick a bilingual content field in the current UI language. */
export function usePick() {
  const locale = useLocale() as Locale;
  return (text: L10n) => pick(text, locale);
}
