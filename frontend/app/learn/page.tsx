"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { ErrorBox, Loading } from "@/components/Status";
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
        <p className="text-stone-600">{t("completed", { passed, total: data.length })}</p>
      </div>
      <ol className="space-y-4">
        {data.map((m) => (
          <li key={m.id}>
            <Link
              href={`/learn/${m.id}`}
              className="card block transition hover:border-teal-600 hover:shadow-md"
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-sm text-stone-500">{t("module", { n: m.position })}</p>
                  <h2 className="text-xl font-semibold">{pick(m.title)}</h2>
                  <p className="mt-1 text-stone-600">{pick(m.description)}</p>
                  <p className="mt-2 text-sm text-stone-500">
                    {t("counts", { lessons: m.lesson_count, questions: m.question_count })}
                  </p>
                </div>
                <ModuleBadge module={m} />
              </div>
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
      <span className="shrink-0 rounded-full bg-teal-100 px-3 py-1 text-sm font-medium text-teal-800">
        {t("passedBadge", { score: m.best_score ?? 0 })}
      </span>
    );
  if (m.best_score !== null)
    return (
      <span className="shrink-0 rounded-full bg-amber-100 px-3 py-1 text-sm font-medium text-amber-800">
        {t("bestBadge", { best: m.best_score, need: m.pass_threshold })}
      </span>
    );
  return null;
}
