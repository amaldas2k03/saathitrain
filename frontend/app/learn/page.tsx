"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { ErrorBox, Loading } from "@/components/Status";
import { ICONS, Icon } from "@/components/ui";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { usePick } from "@/lib/i18n";
import type { ModuleSummary } from "@/lib/types";

export default function LearnPage() {
  const user = useRequireUser();
  const t = useTranslations("learn");
  const pick = usePick();
  const { data, error, reload } = useApi<ModuleSummary[]>(user ? "/modules" : null);

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <Loading />;

  const passed = data.filter((m) => m.passed).length;
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t("title")}</h1>
        <p className="text-text-muted">{t("completed", { passed, total: data.length })}</p>
        <div className="mt-3 flex gap-1" aria-hidden>
          {data.map((m) => (
            <span key={m.id} className={`h-1.5 flex-1 rounded-full ${m.passed ? "bg-accent" : "bg-surface-muted"}`} />
          ))}
        </div>
      </div>
      <ol className="space-y-3">
        {data.map((m) => (
          <li key={m.id}>
            <Link
              href={`/learn/${m.id}`}
              className="card block p-4 transition hover:border-accent sm:p-5"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm text-text-muted">{t("module", { n: m.position })}</p>
                <ModuleBadge module={m} />
              </div>
              <h2 className="mt-1 text-xl font-semibold">{pick(m.title)}</h2>
              <p className="mt-1 text-text-muted">{pick(m.description)}</p>
              <p className="mt-2 text-sm text-text-muted">
                {t("counts", { lessons: m.lesson_count, questions: m.question_count })}
              </p>
            </Link>
          </li>
        ))}
      </ol>
    </div>
  );
}

function ModuleBadge({ module: m }: { module: ModuleSummary }) {
  const t = useTranslations("learn");
  if (m.passed)
    return (
      <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-score-high-bg px-3 py-1 text-sm font-medium text-score-high">
        <Icon d={ICONS.check} />
        {t("passedBadge", { score: m.best_score ?? 0 })}
      </span>
    );
  if (m.best_score !== null)
    return (
      <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-score-mid-bg px-3 py-1 text-sm font-medium text-score-mid">
        <Icon d={ICONS.dash} />
        {t("bestBadge", { best: m.best_score, need: m.pass_threshold })}
      </span>
    );
  return null;
}
