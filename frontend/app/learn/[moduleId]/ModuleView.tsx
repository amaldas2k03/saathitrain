"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ErrorBox, Loading } from "@/components/Status";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { usePick } from "@/lib/i18n";
import type { ModuleDetail } from "@/lib/types";

export function ModuleView() {
  const { moduleId } = useParams<{ moduleId: string }>();
  const user = useRequireUser();
  const t = useTranslations("learn");
  const pick = usePick();
  const { data: m, error, reload } = useApi<ModuleDetail>(user ? `/modules/${moduleId}` : null);

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!m) return <Loading />;

  return (
    <div className="space-y-6">
      <Link href="/learn" className="text-sm text-teal-700 hover:underline">
        {t("allModules")}
      </Link>
      <div>
        <p className="text-sm text-stone-500">{t("module", { n: m.position })}</p>
        <h1 className="text-3xl font-bold">{pick(m.title)}</h1>
        <p className="mt-1 text-stone-600">{pick(m.description)}</p>
      </div>

      <ol className="card divide-y divide-stone-100 p-0">
        {m.lessons.map((l, i) => (
          <li key={l.id}>
            <Link
              href={`/learn/${m.id}/lessons/${l.id}`}
              className="flex items-center gap-4 px-5 py-4 hover:bg-stone-50"
            >
              <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-teal-50 font-semibold text-teal-800">
                {i + 1}
              </span>
              <span className="font-medium">{pick(l.title)}</span>
            </Link>
          </li>
        ))}
      </ol>

      {m.question_count > 0 && (
        <div className="card flex flex-wrap items-center justify-between gap-4 bg-teal-50/50">
          <div>
            <h2 className="font-semibold">{t("quizTitle")}</h2>
            <p className="text-sm text-stone-600">
              {t("quizMeta", { count: m.question_count, threshold: m.pass_threshold })}
              {m.best_score !== null && t("yourBest", { best: m.best_score })}
            </p>
          </div>
          <Link href={`/learn/${m.id}/quiz`} className="btn-primary">
            {m.passed ? t("retakeQuiz") : t("takeQuiz")}
          </Link>
        </div>
      )}
    </div>
  );
}
