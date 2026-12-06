"use client";

import { useFormatter, useTranslations } from "next-intl";
import Link from "next/link";
import { CompetencyRadar, TrendChart } from "@/components/charts";
import { CRITERIA } from "@/lib/rubric";
import type { CompetencyProfile } from "@/lib/types";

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
  return (
    <div className="space-y-6">
      <div className="grid gap-6 md:grid-cols-2">
        <section className="card space-y-2">
          <h2 className="font-semibold">{t("profile.competencyTitle")}</h2>
          <p className="text-sm text-stone-500">
            {t("profile.competencyIntro", { count: p.sessions_evaluated })}
          </p>
          <CompetencyRadar averages={p.averages} />
          <dl className="grid grid-cols-2 gap-x-4 gap-y-1 text-sm">
            {CRITERIA.map((c) => (
              <div key={c} className="flex justify-between gap-2">
                <dt className="text-stone-600">{t(`rubric.${c}`)}</dt>
                <dd className="font-medium">{p.averages[c]?.toFixed(1) ?? "–"}</dd>
              </div>
            ))}
          </dl>
        </section>
        <section className="card space-y-2">
          <h2 className="font-semibold">{t("profile.trendTitle")}</h2>
          <TrendChart trend={p.trend} onSelect={onSelectSession} />
        </section>
      </div>

      {recent.length > 0 && (
        <section className="space-y-2">
          <h2 className="text-lg font-semibold">{t("profile.sessions")}</h2>
          <ul className="card divide-y divide-stone-100 p-0">
            {recent.map((s) => (
              <li key={s.session_id}>
                <Link
                  href={sessionHref(s.session_id)}
                  className="flex items-center justify-between gap-4 px-5 py-3 hover:bg-stone-50"
                >
                  <span>
                    <span className="font-medium">{s.persona}</span>
                    <span className="ml-2 text-sm text-stone-500">
                      {format.dateTime(new Date(s.date), { dateStyle: "medium" })}
                    </span>
                  </span>
                  <span className="flex items-center gap-3 text-sm">
                    {s.flagged && (
                      <span className="rounded-full bg-red-100 px-2 py-0.5 font-medium text-red-800">
                        {t("profile.flagged")}
                      </span>
                    )}
                    <span className="font-semibold">{s.overall.toFixed(1)} / 5</span>
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
