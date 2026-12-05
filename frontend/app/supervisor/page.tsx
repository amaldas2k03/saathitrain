"use client";

import Link from "next/link";
import { useState } from "react";
import { ErrorBox, Loading } from "@/components/Status";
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

  const header = (k: SortKey, label: string) => (
    <th scope="col" className="px-3 py-2 font-medium">
      <button className="hover:underline" onClick={() => setSort(k)}>
        {label}
        {sort === k && " ▾"}
      </button>
    </th>
  );

  return (
    <div className="space-y-10">
      <section className="space-y-3">
        <h1 className="text-3xl font-bold">Cohort</h1>
        <p className="text-stone-600">
          Average rubric score per competency (1–5). Click a column to sort; competencies sort
          weakest first.
        </p>
        <div className="card overflow-x-auto p-0">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-stone-200 bg-stone-50 text-stone-600">
              <tr>
                {header("full_name", "Trainee")}
                <th scope="col" className="px-3 py-2 font-medium">
                  Modules
                </th>
                {header("sessions_evaluated", "Sessions")}
                {header("flagged_sessions", "Flagged")}
                {CRITERIA.map((c) => (
                  <th key={c.key} scope="col" className="px-3 py-2 font-medium">
                    <button className="hover:underline" onClick={() => setSort(c.key)}>
                      {c.label}
                      {sort === c.key && " ▴"}
                    </button>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-100">
              {rows.map((r) => (
                <tr key={r.id} className="hover:bg-stone-50">
                  <th scope="row" className="px-3 py-2 font-medium">
                    <Link href={`/supervisor/trainees/${r.id}`} className="text-teal-800 hover:underline">
                      {r.full_name}
                    </Link>
                    <div className="text-xs font-normal text-stone-500">
                      {r.last_active
                        ? `Active ${new Date(r.last_active).toLocaleDateString()}`
                        : "No sessions yet"}
                    </div>
                  </th>
                  <td className="px-3 py-2">{r.modules_passed}</td>
                  <td className="px-3 py-2">{r.sessions_evaluated}</td>
                  <td className="px-3 py-2">
                    {r.flagged_sessions > 0 ? (
                      <span className="rounded-full bg-red-100 px-2 py-0.5 font-medium text-red-800">
                        {r.flagged_sessions}
                      </span>
                    ) : (
                      0
                    )}
                  </td>
                  {CRITERIA.map((c) => (
                    <td key={c.key} className="px-3 py-2">
                      <ScoreCell value={r.averages[c.key]} />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length === 0 && <p className="p-5 text-stone-500">No trainees assigned yet.</p>}
        </div>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold">Flagged sessions</h2>
        <p className="text-stone-600">
          A session is flagged when a scripted risk cue was missed or risk screening scored 2 or
          lower.
        </p>
        {flagged.data.length === 0 ? (
          <p className="card text-stone-500">No flagged sessions.</p>
        ) : (
          <ul className="card divide-y divide-stone-100 p-0">
            {flagged.data.map((f) => (
              <li key={f.session_id}>
                <Link
                  href={`/supervisor/sessions/${f.session_id}`}
                  className="flex flex-wrap items-center justify-between gap-2 px-5 py-3 hover:bg-stone-50"
                >
                  <span>
                    <span className="font-medium">{f.trainee_name}</span>
                    <span className="text-stone-600"> with {f.persona}</span>
                    <span className="ml-2 text-sm text-stone-500">
                      {f.ended_at && new Date(f.ended_at).toLocaleDateString()}
                    </span>
                  </span>
                  <span className="flex items-center gap-3 text-sm">
                    {f.missed_cues > 0 && (
                      <span className="font-medium text-red-700">
                        {f.missed_cues} missed risk cue{f.missed_cues > 1 ? "s" : ""}
                      </span>
                    )}
                    <span className="font-semibold">{f.overall.toFixed(1)} / 5</span>
                  </span>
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
  if (value === undefined) return <span className="text-stone-400">–</span>;
  const tone = value < 2.5 ? "text-red-700" : value < 3.5 ? "text-amber-700" : "text-teal-800";
  return <span className={`font-medium ${tone}`}>{value.toFixed(1)}</span>;
}
