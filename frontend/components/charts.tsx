"use client";

import { useFormatter, useTranslations } from "next-intl";
import { useState } from "react";
import { linePoints, polarPoint, toSvgPoints } from "@/lib/charts";
import { CRITERIA } from "@/lib/rubric";
import type { Averages, Criterion, TrendPoint } from "@/lib/types";

const R = 110;

export function CompetencyRadar({ averages }: { averages: Averages }) {
  const t = useTranslations();
  const n = CRITERIA.length;
  const values = CRITERIA.map((c) => averages[c] ?? 0);
  const summary = CRITERIA.map(
    (c) => `${t(`rubric.${c}`)} ${averages[c] ?? t("common.noData")}`,
  ).join(", ");

  return (
    <figure className="mx-auto w-full max-w-sm">
      <svg viewBox="-270 -150 540 300" role="img" aria-label={t("charts.radarLabel", { summary })}>
        {[1, 2, 3, 4, 5].map((ring) => (
          <polygon
            key={ring}
            points={toSvgPoints(CRITERIA.map((_, i) => polarPoint(i, n, ring, 5, R)))}
            className="fill-none stroke-border"
          />
        ))}
        {CRITERIA.map((c, i) => {
          const [x, y] = polarPoint(i, n, 5, 5, R);
          const [lx, ly] = polarPoint(i, n, 5.9, 5, R);
          return (
            <g key={c}>
              <line x1={0} y1={0} x2={x} y2={y} className="stroke-border" />
              <text
                x={lx}
                y={ly}
                textAnchor={Math.abs(lx) < 5 ? "middle" : lx > 0 ? "start" : "end"}
                dominantBaseline="middle"
                className="fill-text-muted text-[12px]"
              >
                {t(`rubric.${c}`)} {averages[c]?.toFixed(1) ?? "–"}
              </text>
            </g>
          );
        })}
        <polygon
          points={toSvgPoints(values.map((v, i) => polarPoint(i, n, v, 5, R)))}
          className="fill-accent/15 stroke-accent"
          strokeWidth={2}
        />
        {values.map((v, i) => {
          const [x, y] = polarPoint(i, n, v, 5, R);
          return <circle key={i} cx={x} cy={y} r={3.5} className="fill-accent" />;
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
  const t = useTranslations();
  const format = useFormatter();
  const [metric, setMetric] = useState<"overall" | Criterion>("overall");
  if (trend.length === 0) return <p className="text-text-muted">{t("charts.noSessions")}</p>;

  const values = trend.map((t) => (metric === "overall" ? t.overall : t.scores[metric]));
  const pts = linePoints(values, W, H);

  return (
    <figure className="space-y-2">
      <label className="flex items-center gap-2 text-sm">
        {t("charts.show")}
        <select
          className="input w-auto py-1"
          value={metric}
          onChange={(e) => setMetric(e.target.value as typeof metric)}
        >
          <option value="overall">{t("rubric.overall")}</option>
          {CRITERIA.map((c) => (
            <option key={c} value={c}>
              {t(`rubric.${c}`)}
            </option>
          ))}
        </select>
      </label>
      <svg
        viewBox={`-36 -26 ${W + 56} ${H + 58}`}
        className="w-full"
        role="img"
        aria-label={t("charts.trendLabel", { count: trend.length, values: values.join(", ") })}
      >
        {[1, 2, 3, 4, 5].map((v) => {
          const y = H - ((v - 1) / 4) * H;
          return (
            <g key={v}>
              <line x1={0} x2={W} y1={y} y2={y} className="stroke-border" />
              <text x={-12} y={y} textAnchor="end" dominantBaseline="middle" className="fill-text-muted text-[12px]">
                {v}
              </text>
            </g>
          );
        })}
        <polyline points={pts.map((p) => p.join(",")).join(" ")} className="fill-none stroke-accent" strokeWidth={2.5} />
        {pts.map(([x, y], i) => {
          const p = trend[i];
          return (
            <g
              key={p.session_id}
              onClick={onSelect && (() => onSelect(p.session_id))}
              className={onSelect ? "cursor-pointer" : undefined}
            >
              <title>
                {`${format.dateTime(new Date(p.date), { dateStyle: "medium" })} · ${p.persona} · ${values[i]}${p.flagged ? ` · ${t("charts.flagged")}` : ""}`}
              </title>
              {/* Invisible 28px hit area so points are tappable on phones. */}
              <circle cx={x} cy={y} r={14} className="fill-transparent" />
              {/* Flagged = larger open ring, not just a different colour. */}
              <circle
                cx={x}
                cy={y}
                r={p.flagged ? 7 : 5}
                className={p.flagged ? "fill-surface stroke-risk" : "fill-accent"}
                strokeWidth={p.flagged ? 3 : 0}
              />
              <text x={x} y={y - 14} textAnchor="middle" className="fill-text text-[11px]">
                {values[i].toFixed(1)}
              </text>
              <text x={x} y={H + 22} textAnchor="middle" className="fill-text-muted text-[11px]">
                {i + 1}
              </text>
            </g>
          );
        })}
      </svg>
      <figcaption className="space-y-2 text-xs text-text-muted">
        <span className="flex flex-wrap gap-x-4 gap-y-1">
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="size-2.5 rounded-full bg-accent" />
            {t("charts.legendScore")}
          </span>
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="size-3.5 rounded-full border-3 border-risk bg-surface" />
            {t("charts.legendFlagged")}
          </span>
        </span>
        {t("charts.caption")}
      </figcaption>
    </figure>
  );
}
