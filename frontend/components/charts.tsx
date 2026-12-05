"use client";

import { useState } from "react";
import { linePoints, polarPoint, toSvgPoints } from "@/lib/charts";
import { CRITERIA } from "@/lib/rubric";
import type { Averages, Criterion, TrendPoint } from "@/lib/types";

const R = 110;

export function CompetencyRadar({ averages }: { averages: Averages }) {
  const n = CRITERIA.length;
  const values = CRITERIA.map((c) => averages[c.key] ?? 0);
  const summary = CRITERIA.map((c) => `${c.label} ${averages[c.key] ?? "no data"}`).join(", ");

  return (
    <figure className="mx-auto w-full max-w-sm">
      <svg viewBox="-230 -150 460 300" role="img" aria-label={`Competency radar: ${summary}`}>
        {[1, 2, 3, 4, 5].map((ring) => (
          <polygon
            key={ring}
            points={toSvgPoints(CRITERIA.map((_, i) => polarPoint(i, n, ring, 5, R)))}
            className="fill-none stroke-stone-200"
          />
        ))}
        {CRITERIA.map((c, i) => {
          const [x, y] = polarPoint(i, n, 5, 5, R);
          const [lx, ly] = polarPoint(i, n, 5.9, 5, R);
          return (
            <g key={c.key}>
              <line x1={0} y1={0} x2={x} y2={y} className="stroke-stone-200" />
              <text
                x={lx}
                y={ly}
                textAnchor={Math.abs(lx) < 5 ? "middle" : lx > 0 ? "start" : "end"}
                dominantBaseline="middle"
                className="fill-stone-600 text-[12px]"
              >
                {c.label}
              </text>
            </g>
          );
        })}
        <polygon
          points={toSvgPoints(values.map((v, i) => polarPoint(i, n, v, 5, R)))}
          className="fill-teal-600/25 stroke-teal-700"
          strokeWidth={2}
        />
        {values.map((v, i) => {
          const [x, y] = polarPoint(i, n, v, 5, R);
          return <circle key={i} cx={x} cy={y} r={3.5} className="fill-teal-700" />;
        })}
      </svg>
    </figure>
  );
}

const W = 320;
const H = 150;

export function TrendChart({
  trend,
  onSelect,
}: {
  trend: TrendPoint[];
  onSelect?: (sessionId: number) => void;
}) {
  const [metric, setMetric] = useState<"overall" | Criterion>("overall");
  if (trend.length === 0) return <p className="text-stone-500">No evaluated sessions yet.</p>;

  const values = trend.map((t) => (metric === "overall" ? t.overall : t.scores[metric]));
  const pts = linePoints(values, W, H);

  return (
    <figure className="space-y-2">
      <label className="flex items-center gap-2 text-sm">
        Show
        <select
          className="input w-auto py-1"
          value={metric}
          onChange={(e) => setMetric(e.target.value as typeof metric)}
        >
          <option value="overall">Overall</option>
          {CRITERIA.map((c) => (
            <option key={c.key} value={c.key}>
              {c.label}
            </option>
          ))}
        </select>
      </label>
      <svg
        viewBox={`-36 -12 ${W + 56} ${H + 44}`}
        className="w-full"
        role="img"
        aria-label={`Score trend over ${trend.length} sessions: ${values.join(", ")}`}
      >
        {[1, 2, 3, 4, 5].map((v) => {
          const y = H - ((v - 1) / 4) * H;
          return (
            <g key={v}>
              <line x1={0} x2={W} y1={y} y2={y} className="stroke-stone-200" />
              <text x={-12} y={y} textAnchor="end" dominantBaseline="middle" className="fill-stone-500 text-[12px]">
                {v}
              </text>
            </g>
          );
        })}
        <polyline points={pts.map((p) => p.join(",")).join(" ")} className="fill-none stroke-teal-700" strokeWidth={2.5} />
        {pts.map(([x, y], i) => {
          const t = trend[i];
          return (
            <g
              key={t.session_id}
              onClick={onSelect && (() => onSelect(t.session_id))}
              className={onSelect ? "cursor-pointer" : undefined}
            >
              <title>
                {`${new Date(t.date).toLocaleDateString()} · ${t.persona} · ${values[i]}${t.flagged ? " · flagged" : ""}`}
              </title>
              <circle cx={x} cy={y} r={t.flagged ? 7 : 5} className={t.flagged ? "fill-red-500" : "fill-teal-700"} />
              <text x={x} y={H + 22} textAnchor="middle" className="fill-stone-500 text-[11px]">
                {i + 1}
              </text>
            </g>
          );
        })}
      </svg>
      <figcaption className="text-xs text-stone-500">
        Sessions in order (1 = oldest). Red points are flagged sessions.
      </figcaption>
    </figure>
  );
}
