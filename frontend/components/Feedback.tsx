"use client";

import { useTranslations } from "next-intl";
import type { Evaluation } from "@/lib/types";

export function Feedback({ evaluation: ev }: { evaluation: Evaluation }) {
  const t = useTranslations();
  return (
    <section className="space-y-4" aria-labelledby="feedback-title">
      <div className="card flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 id="feedback-title" className="text-xl font-semibold">
            {t("feedback.title")}
          </h2>
          {/* Evaluator output is English; it is shown as written, never machine-translated. */}
          <p className="text-stone-600" lang="en">
            {ev.summary}
          </p>
        </div>
        <p className="text-3xl font-bold text-teal-800">
          {ev.overall.toFixed(1)}
          <span className="text-base font-normal text-stone-500"> / 5</span>
        </p>
      </div>

      {ev.warnings.map((w) => (
        <p
          key={w}
          role="alert"
          lang="en"
          className="rounded-xl border border-red-300 bg-red-50 p-4 font-medium text-red-900"
        >
          ⚠️ {w}
        </p>
      ))}

      <ul className="space-y-3">
        {ev.scores.map((s) => (
          <li key={s.criterion} className="card space-y-2">
            <div className="flex items-center justify-between gap-4">
              <h3 className="font-semibold">{t(`rubric.${s.criterion}`)}</h3>
              <ScoreDots score={s.score} />
            </div>
            {s.evidence && (
              <blockquote className="border-l-4 border-teal-200 pl-3 text-stone-600 italic">
                &ldquo;{s.evidence}&rdquo;
              </blockquote>
            )}
            <p className="text-sm">
              <span className="font-medium text-amber-700">{t("feedback.tryNext")} </span>
              <span lang="en">{s.tip}</span>
            </p>
          </li>
        ))}
      </ul>
      <p className="text-xs text-stone-500">{t("feedback.llmNote")}</p>
    </section>
  );
}

function ScoreDots({ score }: { score: number }) {
  const t = useTranslations("feedback");
  return (
    <span className="flex items-center gap-1" aria-label={t("score", { score })}>
      {[1, 2, 3, 4, 5].map((i) => (
        <span
          key={i}
          className={`h-3 w-3 rounded-full ${i <= score ? "bg-teal-600" : "bg-stone-200"}`}
        />
      ))}
      <span className="ml-2 text-sm font-medium">{score}/5</span>
    </span>
  );
}
