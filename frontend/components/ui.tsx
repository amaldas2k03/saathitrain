"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

/** Icon paths, drawn on a 16 or 20px grid to match the Figma icon set. */
export const ICONS = {
  check: "M3 8.5 6.5 12 13 4.5",
  dash: "M4 8h8",
  down: "M8 3v9.5M4.5 9 8 12.5 11.5 9",
  alert: "M10 2.5 18.5 17h-17ZM10 7.5v4M10 14v.2",
  info: "M10 9v5M10 6.2v.2",
  flag: "M3.5 14.5V2M3.5 2.5h9l-2 3 2 3h-9",
  bulb: "M6 14h4M5 9.5 4 7.5l.5-3L8 2l3.5 2.5.5 3-1 2-1 2H6Z",
  chevronLeft: "M12.5 4.5 7 10l5.5 5.5",
  chevronRight: "M7.5 4.5 13 10l-5.5 5.5",
  sort: "M5 3v10M2.5 10.5 5 13l2.5-2.5M11 13V3M8.5 5.5 11 3l2.5 2.5",
  book: "M2.5 4H8l2 2v11l-2-1.5H2.5ZM17.5 4H12l-2 2v11l2-1.5h5.5Z",
  chat: "M3 4h14v9.5H8l-3.5 3v-3H3Z",
  chart: "M4 16.5v-6M10 16.5V4M16 16.5V8",
};

export function Icon({
  d,
  size = 16,
  circle,
  className = "",
}: {
  d: string;
  size?: number;
  circle?: boolean;
  className?: string;
}) {
  return (
    <svg
      aria-hidden
      width={size}
      height={size}
      viewBox={`0 0 ${size} ${size}`}
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={`shrink-0 ${className}`}
    >
      {circle && <circle cx={size / 2} cy={size / 2} r={size / 2 - 2} />}
      <path d={d} />
    </svg>
  );
}

export const LEVELS = {
  high: { tone: "bg-score-high-bg text-score-high", bar: "bg-score-high", icon: ICONS.check },
  mid: { tone: "bg-score-mid-bg text-score-mid", bar: "bg-score-mid", icon: ICONS.dash },
  low: { tone: "bg-score-low-bg text-score-low", bar: "bg-score-low", icon: ICONS.down },
};
/** Same cut-offs everywhere: 3.5+ strong, 2.5–3.4 developing, below 2.5 needs support. */
export const level = (score: number) => (score >= 3.5 ? "high" : score >= 2.5 ? "mid" : "low");

/** Number + icon + tint, so the level never depends on colour alone. */
export function ScorePill({ score, label }: { score: number; label?: string }) {
  const t = useTranslations("feedback");
  const l = LEVELS[level(score)];
  return (
    <span
      className={`inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-1 text-sm font-medium ${l.tone}`}
      aria-label={t("score", { score })}
    >
      <Icon d={l.icon} />
      {label ?? score.toFixed(1)}
    </span>
  );
}

/** Risk-red badge with a flag icon: the only red outside the missed-cue banner. */
export function FlagBadge({ children, icon = ICONS.flag }: { children: ReactNode; icon?: string }) {
  return (
    <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-risk-bg px-2.5 py-1 text-sm font-medium text-risk">
      {/* The alert glyph is drawn on the 20px grid; scale it to 16px. */}
      <Icon d={icon} size={icon === ICONS.alert ? 20 : 16} className="size-4" />
      {children}
    </span>
  );
}

/** Legend for score pills, shown wherever scores are compared. */
export function ScoreLegend() {
  const t = useTranslations("supervisor");
  return (
    <ul className="flex flex-wrap items-center gap-x-3 gap-y-2 text-xs text-text-muted">
      {(
        [
          [4, "3.5+", t("levelHigh")],
          [3, "2.5–3.4", t("levelMid")],
          [1, "<2.5", t("levelLow")],
        ] as const
      ).map(([score, range, label]) => (
        <li key={range} className="flex items-center gap-1">
          <span aria-hidden>
            <ScorePill score={score} label={range} />
          </span>
          {label}
          <span className="sr-only"> ({range})</span>
        </li>
      ))}
    </ul>
  );
}
