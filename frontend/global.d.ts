import type en from "./messages/en.json";

// Type-check translation keys against the English catalogue.
declare module "next-intl" {
  interface AppConfig {
    Messages: typeof en;
    Locale: "en" | "hi";
  }
}
