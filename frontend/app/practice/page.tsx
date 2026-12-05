"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ErrorBox, Loading } from "@/components/Status";
import { api, ApiError, toApiError, useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { pick } from "@/lib/l10n";
import { DIFFICULTY } from "@/lib/rubric";
import type { Language, Persona, SessionDetail, SessionSummary } from "@/lib/types";

const STATUS: Record<SessionSummary["status"], string> = {
  active: "In progress",
  evaluated: "Feedback ready",
  eval_failed: "Feedback pending",
};

export default function PracticePage() {
  const user = useRequireUser(["trainee"]);
  const router = useRouter();
  const personas = useApi<Persona[]>(user ? "/personas" : null);
  const sessions = useApi<SessionSummary[]>(user ? "/roleplay/sessions" : null);
  const [language, setLanguage] = useState<Language>("en");
  const [starting, setStarting] = useState<number | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  async function start(personaId: number) {
    setStarting(personaId);
    setError(null);
    try {
      const s = await api<SessionDetail>("/roleplay/sessions", {
        method: "POST",
        json: { persona_id: personaId, language },
      });
      router.push(`/practice/${s.id}`);
    } catch (e) {
      setError(toApiError(e));
      setStarting(null);
    }
  }

  const loadError = personas.error ?? sessions.error;
  if (loadError) return <ErrorBox error={loadError} onRetry={personas.reload} />;
  if (!personas.data || !sessions.data) return <Loading />;

  return (
    <div className="space-y-10">
      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold">Practice a conversation</h1>
            <p className="text-stone-600">
              Pick a client. They are AI role-play characters. Nothing here is a real person.
            </p>
          </div>
          <label className="flex items-center gap-2 text-sm">
            Client speaks
            <select
              className="input w-auto py-1"
              value={language}
              onChange={(e) => setLanguage(e.target.value as Language)}
            >
              <option value="en">English</option>
              <option value="hinglish">Hinglish</option>
            </select>
          </label>
        </div>
        {error && <ErrorBox error={error} />}
        <ul className="grid gap-4 sm:grid-cols-2">
          {personas.data.map((p) => (
            <li key={p.id} className="card flex flex-col gap-3">
              <div className="flex items-start justify-between gap-2">
                <h2 className="text-lg font-semibold">
                  {p.name}, {p.age}
                </h2>
                <span className="rounded-full bg-stone-100 px-2 py-0.5 text-xs text-stone-700">
                  {DIFFICULTY[p.difficulty]}
                </span>
              </div>
              <p className="flex-1 text-stone-600">{pick(p.summary)}</p>
              <button
                className="btn-primary self-start"
                disabled={starting !== null}
                onClick={() => start(p.id)}
              >
                {starting === p.id ? "Starting…" : "Start session"}
              </button>
            </li>
          ))}
        </ul>
      </section>

      {sessions.data.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-xl font-semibold">Your sessions</h2>
          <ul className="card divide-y divide-stone-100 p-0">
            {sessions.data.map((s) => (
              <li key={s.id}>
                <Link
                  href={`/practice/${s.id}`}
                  className="flex items-center justify-between gap-4 px-5 py-3 hover:bg-stone-50"
                >
                  <span>
                    <span className="font-medium">{s.persona.name}</span>
                    <span className="ml-2 text-sm text-stone-500">
                      {new Date(s.started_at).toLocaleString()}
                    </span>
                  </span>
                  <span className="text-sm text-stone-600">{STATUS[s.status]}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
