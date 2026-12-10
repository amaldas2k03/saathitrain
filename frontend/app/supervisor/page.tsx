"use client";

import { useFormatter, useTranslations } from "next-intl";
import Link from "next/link";
import { useState } from "react";
import { ErrorBox, Loading } from "@/components/Status";
import { FlagBadge, ICONS, Icon, ScoreLegend, ScorePill } from "@/components/ui";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { CRITERIA } from "@/lib/rubric";
import type { Criterion, FlaggedSession, TraineeRow } from "@/lib/types";

type SortKey = "full_name" | "sessions_evaluated" | "flagged_sessions" | Criterion;

export default function SupervisorDashboard() {
  const user = useRequireUser(["supervisor", "admin"]);
  const cohort = useApi<TraineeRow[]>(user ? "/supervisor/trainees" : null);
  const flagged = useApi<FlaggedSession[]>(user ? "/supervisor/flagged-sessions" : null);
  const [sort, setSort] = useState<SortKey>("full_name");
  const t = useTranslations();
  const format = useFormatter();
  const date = (iso: string) => format.dateTime(new Date(iso), { dateStyle: "medium" });

  const error = cohort.error ?? flagged.error;
  if (error) return <ErrorBox error={error} onRetry={cohort.reload} />;
  if (!cohort.data || !flagged.data) return <Loading />;

  const value = (r: TraineeRow, k: SortKey) =>
    k === "full_name" || k === "sessions_evaluated" || k === "flagged_sessions"
      ? r[k]
      : (r.averages[k] ?? -1);
  const rows = [...cohort.data].sort((a, b) => {
    const [x, y] = [value(a, sort), value(b, sort)];
    // Names ascending; numbers descending, except competencies ascending (weakest first).
    if (typeof x === "string") return x.localeCompare(y as string);
    return sort === "sessions_evaluated" || sort === "flagged_sessions"
      ? (y as number) - (x as number)
      : (x as number) - (y as number);
  });

  const isCriterion = (k: SortKey): k is Criterion => (CRITERIA as readonly string[]).includes(k);
  const sortOptions: [SortKey, string][] = [
    ["full_name", t("supervisor.trainee")],
    ["sessions_evaluated", t("supervisor.sessions")],
    ["flagged_sessions", t("supervisor.flagged")],
    ...CRITERIA.map((c): [SortKey, string] => [
      c,
      t("supervisor.sortWeakestFirst", { column: t(`rubric.${c}`) }),
    ]),
  ];
  const active = (r: TraineeRow) =>
    r.last_active ? t("supervisor.active", { date: date(r.last_active) }) : t("supervisor.noSessionsYet");

  const header = (k: SortKey | null, label: string) => {
    const on = sort === k;
    return (
      <th
        scope="col"
        aria-sort={on ? (k && (isCriterion(k) || k === "full_name") ? "ascending" : "descending") : undefined}
        className={`px-3 py-2 align-bottom font-medium ${on ? "bg-accent-soft text-accent" : ""}`}
      >
        {k ? (
          <button className="flex min-h-11 items-end gap-1 text-left hover:underline" onClick={() => setSort(k)}>
            {label}
            <Icon d={ICONS.sort} className={on ? "text-accent" : "text-border-strong"} />
          </button>
        ) : (
          label
        )}
      </th>
    );
  };

  return (
    <div className="space-y-10">
      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="space-y-1">
            <h1 className="text-3xl font-bold">{t("supervisor.cohort")}</h1>
            <p className="text-text-muted">
              {t("supervisor.traineeCount", { count: rows.length })} · {t("supervisor.cohortIntro")}
            </p>
          </div>
          <ScoreLegend />
        </div>

        {rows.length === 0 && <p className="card text-text-muted">{t("supervisor.noTrainees")}</p>}

        {/* Phones: one card per trainee instead of a table that hides most scores off-screen. */}
        {rows.length > 0 && (
          <div className="space-y-3 sm:hidden">
            <label className="sr-only" htmlFor="cohort-sort">
              {t("charts.show")}
            </label>
            <select
              id="cohort-sort"
              className="input font-medium"
              value={sort}
              onChange={(e) => setSort(e.target.value as SortKey)}
            >
              {sortOptions.map(([k, label]) => (
                <option key={k} value={k}>
                  {label}
                </option>
              ))}
            </select>
            <ul className="space-y-3">
              {rows.map((r) => (
                <li key={r.id}>
                  <Link href={`/supervisor/trainees/${r.id}`} className="card block space-y-3 p-4">
                    <span className="flex min-h-11 items-center gap-2">
                      <span className="flex-1">
                        <span className="block text-lg font-semibold">{r.full_name}</span>
                        <span className="text-xs text-text-muted">{active(r)}</span>
                      </span>
                      <Icon d={ICONS.chevronRight} size={20} />
                    </span>
                    <span className="flex items-center justify-between gap-2 text-sm text-text-muted">
                      {t("supervisor.cardStats", { modules: r.modules_passed, sessions: r.sessions_evaluated })}
                      {r.flagged_sessions > 0 ? (
                        <FlagBadge>{t("supervisor.flaggedCount", { count: r.flagged_sessions })}</FlagBadge>
                      ) : (
                        t("supervisor.flaggedCount", { count: 0 })
                      )}
                    </span>
                    <span className="block divide-y divide-border rounded-xl bg-bg px-3">
                      {CRITERIA.map((c) => (
                        <span key={c} className="flex min-h-10 items-center justify-between gap-2 text-sm">
                          <span className={sort === c ? "font-medium text-accent" : "text-text-muted"}>
                            {t(`rubric.${c}`)}
                          </span>
                          <ScoreCell value={r.averages[c]} />
                        </span>
                      ))}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        )}

        {rows.length > 0 && (
          <div className="card hidden overflow-hidden p-0 sm:block">
            <table className="w-full table-fixed text-left text-sm">
              <colgroup>
                <col className="w-40" />
                <col className="w-18" />
                <col className="w-18" />
                <col className="w-20" />
              </colgroup>
              <thead className="border-b border-border bg-surface-muted text-text-muted">
                <tr>
                  {header("full_name", t("supervisor.trainee"))}
                  {header(null, t("supervisor.modules"))}
                  {header("sessions_evaluated", t("supervisor.sessions"))}
                  {header("flagged_sessions", t("supervisor.flagged"))}
                  {CRITERIA.map((c) => header(c, t(`rubric.${c}`)))}
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {rows.map((r) => (
                  <tr key={r.id} className="hover:bg-bg">
                    <th scope="row" className="px-3 py-3 font-medium">
                      <Link href={`/supervisor/trainees/${r.id}`} className="text-accent hover:underline">
                        {r.full_name}
                      </Link>
                      <div className="text-xs font-normal text-text-muted">{active(r)}</div>
                    </th>
                    <td className="px-3 py-3">{r.modules_passed}</td>
                    <td className="px-3 py-3">{r.sessions_evaluated}</td>
                    <td className="px-3 py-3">
                      {r.flagged_sessions > 0 ? <FlagBadge>{r.flagged_sessions}</FlagBadge> : 0}
                    </td>
                    {CRITERIA.map((c) => (
                      <td key={c} className={`px-3 py-3 ${sort === c ? "bg-accent-soft/50" : ""}`}>
                        <ScoreCell value={r.averages[c]} />
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="space-y-3">
        <h2 className="flex items-center gap-2 text-xl font-semibold">
          {t("supervisor.flaggedTitle")}
          {flagged.data.length > 0 && <FlagBadge>{flagged.data.length}</FlagBadge>}
        </h2>
        <p className="text-text-muted">{t("supervisor.flaggedIntro")}</p>
        {flagged.data.length === 0 ? (
          <p className="card text-text-muted">{t("supervisor.noFlagged")}</p>
        ) : (
          <ul className="card divide-y divide-border p-0">
            {flagged.data.map((f) => (
              <li key={f.session_id}>
                <Link
                  href={`/supervisor/sessions/${f.session_id}`}
                  className="flex min-h-14 items-center gap-3 px-4 py-3 hover:bg-bg sm:px-5"
                >
                  <span className="flex flex-1 flex-wrap items-center gap-x-3 gap-y-2">
                    <span>
                      <span className="font-medium">{f.trainee_name}</span>
                      <span className="text-text-muted">{t("supervisor.with", { persona: f.persona })}</span>
                      <span className="block text-sm text-text-muted sm:ml-2 sm:inline">
                        {f.ended_at && date(f.ended_at)}
                      </span>
                    </span>
                    <span className="flex items-center gap-2 sm:ml-auto">
                      <FlagBadge icon={ICONS.alert}>
                        {f.missed_cues > 0
                          ? t("supervisor.missedCues", { count: f.missed_cues })
                          : t("supervisor.riskScreeningReason")}
                      </FlagBadge>
                      <ScorePill score={f.overall} label={`${f.overall.toFixed(1)} / 5`} />
                    </span>
                  </span>
                  <Icon d={ICONS.chevronRight} size={20} />
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

function ScoreCell({ value }: { value: number | undefined }) {
  if (value === undefined) return <span className="text-text-muted">–</span>;
  return <ScorePill score={value} />;
}
