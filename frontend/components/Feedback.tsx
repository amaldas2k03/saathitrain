"use client";

import { useTranslations } from "next-intl";
import type { Evaluation } from "@/lib/types";
import { ICONS, Icon, LEVELS, ScorePill, level } from "./ui";

export function Feedback({ evaluation: ev }: { evaluation: Evaluation }) {
  const t = useTranslations();
  return (
    <section className="space-y-4" aria-labelledby="feedback-title">
      <h2 id="feedback-title" className="text-2xl font-bold">
        {t("feedback.title")}
      </h2>

      {/* Risk first: the one thing a trainee must not miss. Red is used nowhere else. */}
      {ev.warnings.length > 0 && (
        <div
          role="alert"
          className="flex gap-3 rounded-xl border border-l-4 border-risk-border border-l-risk bg-risk-bg p-4"
        >
          <Icon d={ICONS.alert} size={20} className="text-risk" />
          <div className="space-y-1">
            <p className="font-semibold text-risk">
              {t("supervisor.missedCues", { count: ev.warnings.length })}
            </p>
            <ul className="space-y-1 text-sm" lang="en">
              {/* The title already says "missed risk cue", so drop the backend's prefix. */}
              {ev.warnings.map((w) => (
                <li key={w}>{w.replace(/^Missed risk cue:\s*/, "")}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      <div className="card space-y-2">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-sm font-medium text-text-muted">{t("feedback.overallScore")}</p>
            <p className="text-4xl font-bold">
              {ev.overall.toFixed(1)}
              <span className="text-base font-normal text-text-muted"> / 5</span>
            </p>
          </div>
          <ScorePill score={ev.overall} />
        </div>
        {/* Evaluator output is English; it is shown as written, never machine-translated. */}
        <p lang="en">{ev.summary}</p>
      </div>

      <ul className="space-y-3">
        {ev.scores.map((s) => (
          <li key={s.criterion} className="card space-y-3">
            <div className="flex items-center justify-between gap-4">
              <h3 className="text-lg font-semibold">{t(`rubric.${s.criterion}`)}</h3>
              <ScorePill score={s.score} label={`${s.score} / 5`} />
            </div>
            <div className="flex gap-1" aria-hidden>
              {[1, 2, 3, 4, 5].map((i) => (
                <span
                  key={i}
                  className={`h-1.5 flex-1 rounded-full ${i <= s.score ? LEVELS[level(s.score)].bar : "bg-surface-muted"}`}
                />
              ))}
            </div>
            {s.evidence && (
              <blockquote className="border-l-3 border-accent pl-3" lang="en">
                &ldquo;{s.evidence}&rdquo;
              </blockquote>
            )}
            <div className="flex gap-2 rounded-xl bg-surface-muted p-3">
              <Icon
                d={ICONS.bulb}
                size={16}
                className="mt-0.5 text-accent"
              />
              <p className="text-sm">
                <span className="block font-medium text-accent">{t("feedback.tryNext")}</span>
                <span lang="en">{s.tip}</span>
              </p>
            </div>
          </li>
        ))}
      </ul>

      <p className="flex items-center gap-2 rounded-xl border border-border bg-surface-muted p-4 text-sm">
        <Icon d={ICONS.info} size={20} circle className="text-text-muted" />
        {t("feedback.llmNote")}
      </p>
    </section>
  );
}
