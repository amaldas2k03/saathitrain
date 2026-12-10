"use client";

import { useTranslations } from "next-intl";
import type { ApiError } from "@/lib/api";
import { ICONS, Icon } from "./ui";

export function Loading() {
  const t = useTranslations("common");
  return <p className="animate-pulse text-text-muted">{t("loading")}</p>;
}

export function ErrorBox({ error, onRetry }: { error: ApiError; onRetry?: () => void }) {
  const t = useTranslations("common");
  const offline = error.status === 0;
  // Neutral, not red: red is reserved for risk warnings. Offline gets a friendlier note: cached lessons still work.
  return (
    <div role="alert" className="flex gap-3 rounded-xl border border-border bg-surface-muted p-4">
      <Icon
        d={offline ? ICONS.info : ICONS.alert}
        size={20}
        circle={offline}
        className="mt-0.5 text-text-muted"
      />
      <div className="space-y-1">
        {offline ? (
          <>
            <p className="font-semibold">{t("offlineTitle")}</p>
            <p className="text-sm">{t("offlineDetail")}</p>
          </>
        ) : (
          <p>{error.message}</p>
        )}
        {onRetry && (
          <button className="min-h-11 font-medium text-accent underline" onClick={onRetry}>
            {t("tryAgain")}
          </button>
        )}
      </div>
    </div>
  );
}
