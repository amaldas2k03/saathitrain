"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ErrorBox, Loading } from "@/components/Status";
import { api, ApiError, toApiError, useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { usePick } from "@/lib/i18n";
import type { AttemptResult, Quiz } from "@/lib/types";

export function QuizView() {
  const { moduleId } = useParams<{ moduleId: string }>();
  const user = useRequireUser();
  const t = useTranslations("quiz");
  const pick = usePick();
  const { data: quiz, error, reload } = useApi<Quiz>(user ? `/modules/${moduleId}/quiz` : null);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [submitError, setSubmitError] = useState<ApiError | null>(null);
  const [busy, setBusy] = useState(false);

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!quiz) return <Loading />;

  const answered = Object.keys(answers).length;
  const byId = new Map(result?.results.map((r) => [r.question_id, r]));

  async function submit() {
    setBusy(true);
    setSubmitError(null);
    try {
      const r = await api<AttemptResult>(`/modules/${moduleId}/quiz/attempts`, {
        method: "POST",
        json: { answers },
      });
      setResult(r);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) {
      setSubmitError(toApiError(e));
    } finally {
      setBusy(false);
    }
  }

  function retry() {
    setAnswers({});
    setResult(null);
  }

  return (
    <div className="space-y-6">
      <Link href={`/learn/${moduleId}`} className="text-sm text-accent hover:underline">
        {t("back")}
      </Link>
      <h1 className="text-3xl font-bold">{t("title")}</h1>

      {result && (
        <div
          role="status"
          className={`card ${result.passed ? "border-accent bg-accent-soft" : "border-border bg-score-mid-bg"}`}
        >
          <p className="text-2xl font-bold">
            {t(result.passed ? "passed" : "notYet", { score: result.score_pct })}
          </p>
          <p className="text-text-muted">
            {t("passMark", { threshold: quiz.pass_threshold })}{" "}
            {result.passed ? t("wellDone") : t("review")}
          </p>
          <div className="mt-3 flex gap-3">
            <button className="btn-ghost" onClick={retry}>
              {t("tryAgain")}
            </button>
            <Link href="/learn" className="btn-primary">
              {t("backToModules")}
            </Link>
          </div>
        </div>
      )}

      <ol className="space-y-4">
        {quiz.questions.map((q, qi) => {
          const r = byId.get(q.id);
          return (
            <li key={q.id} className="card">
              <fieldset disabled={!!result}>
                <legend className="mb-3 font-semibold">
                  {qi + 1}. {pick(q.prompt)}
                </legend>
                <div className="space-y-2">
                  {q.options.map((opt, oi) => {
                    const chosen = answers[q.id] === oi;
                    const tone = !r
                      ? chosen
                        ? "border-accent bg-accent-soft"
                        : "border-border hover:bg-bg"
                      : oi === r.correct_index
                        ? "border-accent bg-accent-soft"
                        : chosen
                          ? "border-score-low bg-score-low-bg"
                          : "border-border opacity-70";
                    return (
                      <label
                        key={oi}
                        className={`flex cursor-pointer items-center gap-3 rounded-xl border px-4 py-2 ${tone}`}
                      >
                        <input
                          type="radio"
                          name={`q${q.id}`}
                          checked={chosen}
                          onChange={() => setAnswers((a) => ({ ...a, [q.id]: oi }))}
                          className="accent-accent"
                        />
                        {pick(opt)}
                      </label>
                    );
                  })}
                </div>
              </fieldset>
              {r && (
                <p className={`mt-3 text-sm ${r.correct ? "text-accent" : "text-score-low"}`}>
                  {r.correct ? `${t("correct")} ` : r.chosen === null ? `${t("notAnswered")} ` : "✗ "}
                  {pick(r.explanation)}
                </p>
              )}
            </li>
          );
        })}
      </ol>

      {!result && (
        <div className="flex items-center gap-4">
          <button className="btn-primary" onClick={submit} disabled={busy || answered === 0}>
            {busy ? t("submitting") : t("submit")}
          </button>
          <span className="text-sm text-text-muted">
            {t("answered", { answered, total: quiz.questions.length })}
          </span>
        </div>
      )}
      {submitError && <ErrorBox error={submitError} />}
    </div>
  );
}
