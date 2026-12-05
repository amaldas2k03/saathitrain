import type { L10n } from "./types";

export type Locale = "en" | "hi";

/** Pick the localized string, falling back to English when a translation is missing. */
export const pick = (text: L10n, locale: Locale = "en") => text[locale] || text.en;
