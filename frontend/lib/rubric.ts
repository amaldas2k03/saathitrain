import type { Criterion } from "./types";

export const CRITERIA: { key: Criterion; label: string }[] = [
  { key: "empathy", label: "Empathy" },
  { key: "active_listening", label: "Active listening" },
  { key: "open_questions", label: "Open questions" },
  { key: "risk_screening", label: "Risk screening" },
  { key: "referral", label: "Appropriate referral" },
];

export const criterionLabel = (c: Criterion) => CRITERIA.find((x) => x.key === c)?.label ?? c;

export const DIFFICULTY = ["", "Gentle", "Guarded", "Challenging"];
