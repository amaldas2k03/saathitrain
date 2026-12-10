"use client";

import { useFormatter, useTranslations } from "next-intl";
import Link from "next/link";
import { CompetencyRadar, TrendChart } from "@/components/charts";
import { CRITERIA } from "@/lib/rubric";
import type { CompetencyProfile } from "@/lib/types";
import { FlagBadge, ICONS, Icon, ScorePill } from "./ui";

/** Competency radar, trend and session list. `sessionHref` decides where a session links. */
export function ProfileView({
  profile: p,
  sessionHref,
  onSelectSession,
}: {
  profile: CompetencyProfile;
  sessionHref: (id: number) => string;
  onSelectSession?: (id: number) => void;
}) {
  const t = useTranslations();
  const format = useFormatter();
  const recent = [...p.trend].reverse();
  const scored = CRITERIA.filter((c) => p.averages[c] !== undefined);
  const weakest = scored.length > 1 ? scored.reduce((a, b) => (p.averages[b]! < p.averages[a]! ? b : a)) : null;
  return (
    <div className="space-y-6">
      <div className="grid gap-6 md:grid-cols-2">
        <section className="card space-y-3">
          <h2 className="text-lg font-semibold">{t("profile.competencyTitle")}</h2>
          <p className="text-sm text-text-muted">
            {t("profile.competencyIntro", { count: p.sessions_evaluated })}
          </p>
          <CompetencyRadar averages={p.averages} />
          <dl className="divide-y divide-border">
            {CRITERIA.map((c) => (
              <div key={c} className="flex min-h-10 items-center gap-2">
                <dt className="flex-1">{t(`rubric.${c}`)}</dt>
                {c === weakest && (
                  <dd className="rounded-full bg-surface-muted px-2 py-0.5 text-xs text-text-muted">
                    {t("profile.focusArea")}
                  </dd>
                )}
                <dd>
                  {p.averages[c] === undefined ? "–" : <ScorePill score={p.averages[c]!} />}
                </dd>
              </div>
            ))}
          </dl>
        </section>
        <section className="card space-y-3">
          <h2 className="text-lg font-semibold">{t("profile.trendTitle")}</h2>
          {p.trend.length > 0 && <p className="text-sm text-text-muted">{t("charts.trendIntro")}</p>}
          <TrendChart trend={p.trend} onSelect={onSelectSession} />
        </section>
      </div>

      {recent.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-xl font-semibold">{t("profile.sessions")}</h2>
          <ul className="card divide-y divide-border p-0">
            {recent.map((s) => (
              <li key={s.session_id}>
                <Link
                  href={sessionHref(s.session_id)}
                  className="flex min-h-14 items-center gap-3 px-4 py-3 hover:bg-bg sm:px-5"
                >
                  <span className="flex-1">
                    <span className="font-medium">{s.persona}</span>
                    <span className="ml-2 text-sm text-text-muted">
                      {format.dateTime(new Date(s.date), { dateStyle: "medium" })}
                    </span>
                  </span>
                  {s.flagged && <FlagBadge>{t("profile.flagged")}</FlagBadge>}
                  <ScorePill score={s.overall} label={`${s.overall.toFixed(1)} / 5`} />
                  <Icon d={ICONS.chevronRight} size={20} />
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
