"use client";

import { useTranslations } from "next-intl";
import type { ApiError } from "@/lib/api";

export function Loading() {
  const t = useTranslations("common");
  return <p className="animate-pulse text-stone-500">{t("loading")}</p>;
}

export function ErrorBox({ error, onRetry }: { error: ApiError; onRetry?: () => void }) {
  const t = useTranslations("common");
  // Offline (status 0) gets a friendlier note: cached lessons still work.
  return (
    <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-800">
      <p>{error.status === 0 ? t("offline") : error.message}</p>
      {onRetry && (
        <button className="mt-2 underline" onClick={onRetry}>
          {t("tryAgain")}
        </button>
      )}
    </div>
  );
}
