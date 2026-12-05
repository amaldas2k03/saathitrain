"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ErrorBox, Loading } from "@/components/Status";
import { api, ApiError, useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { pick } from "@/lib/l10n";
import type { AttemptResult, Quiz } from "@/lib/types";

export function QuizView() {
  const { moduleId } = useParams<{ moduleId: string }>();
  const user = useRequireUser();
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
      setSubmitError(e instanceof ApiError ? e : new ApiError(0, "Network error"));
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
      <Link href={`/learn/${moduleId}`} className="text-sm text-teal-700 hover:underline">
        ← Back to module
      </Link>
      <h1 className="text-3xl font-bold">Module quiz</h1>

      {result && (
        <div
          role="status"
          className={`card ${result.passed ? "border-teal-300 bg-teal-50" : "border-amber-300 bg-amber-50"}`}
        >
          <p className="text-2xl font-bold">
            {result.passed ? "Passed" : "Not yet"}: {result.score_pct}%
          </p>
          <p className="text-stone-700">
            Pass mark is {quiz.pass_threshold}%.{" "}
            {result.passed ? "Well done!" : "Review the explanations below and try again."}
          </p>
          <div className="mt-3 flex gap-3">
            <button className="btn-ghost" onClick={retry}>
              Try again
            </button>
            <Link href="/learn" className="btn-primary">
              Back to modules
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
                        ? "border-teal-600 bg-teal-50"
                        : "border-stone-200 hover:bg-stone-50"
                      : oi === r.correct_index
                        ? "border-teal-600 bg-teal-50"
                        : chosen
                          ? "border-red-400 bg-red-50"
                          : "border-stone-200 opacity-70";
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
                          className="accent-teal-700"
                        />
                        {pick(opt)}
                      </label>
                    );
                  })}
                </div>
              </fieldset>
              {r && (
                <p className={`mt-3 text-sm ${r.correct ? "text-teal-800" : "text-red-800"}`}>
                  {r.correct ? "✓ Correct. " : r.chosen === null ? "Not answered. " : "✗ "}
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
            {busy ? "Submitting…" : "Submit answers"}
          </button>
          <span className="text-sm text-stone-500">
            {answered} of {quiz.questions.length} answered
          </span>
        </div>
      )}
      {submitError && <ErrorBox error={submitError} />}
    </div>
  );
}
