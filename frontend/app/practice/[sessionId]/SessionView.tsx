"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { Feedback } from "@/components/Feedback";
import { ErrorBox, Loading } from "@/components/Status";
import { api, ApiError, toApiError, useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import type { ChatMessage, SessionDetail } from "@/lib/types";

const MAX_CHARS = 1000;

export function SessionView() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const user = useRequireUser(["trainee"]);
  const loaded = useApi<SessionDetail>(user ? `/roleplay/sessions/${sessionId}` : null);
  const [local, setLocal] = useState<SessionDetail | null>(null);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState<"send" | "end" | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const bottom = useRef<HTMLDivElement>(null);

  const s = local ?? loaded.data;
  const count = s?.messages.length ?? 0;
  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [count, busy]);

  if (loaded.error) return <ErrorBox error={loaded.error} onRetry={loaded.reload} />;
  if (!s) return <Loading />;

  const active = s.status === "active";
  const hasTraineeTurn = s.messages.some((m) => m.role === "trainee");

  async function send(e: FormEvent) {
    e.preventDefault();
    const content = draft.trim();
    if (!content || !s) return;
    setBusy("send");
    setError(null);
    try {
      const reply = await api<ChatMessage>(`/roleplay/sessions/${s.id}/messages`, {
        method: "POST",
        json: { content },
      });
      const mine: ChatMessage = { id: -reply.id, role: "trainee", content, created_at: "" };
      setLocal({ ...s, messages: [...s.messages, mine, reply], turns_left: s.turns_left - 1 });
      setDraft("");
    } catch (err) {
      setError(toApiError(err)); // draft is kept so the trainee can resend
    } finally {
      setBusy(null);
    }
  }

  async function end() {
    if (!s) return;
    setBusy("end");
    setError(null);
    try {
      setLocal(await api<SessionDetail>(`/roleplay/sessions/${s.id}/end`, { method: "POST" }));
    } catch (err) {
      setError(toApiError(err));
      if (s.status === "active") setLocal({ ...s, status: "eval_failed" });
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="space-y-6">
      <Link href="/practice" className="text-sm text-teal-700 hover:underline">
        ← All personas
      </Link>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">
            Session with {s.persona.name}, {s.persona.age}
          </h1>
          <p className="text-sm text-stone-500">
            AI role-play client · {s.language === "hinglish" ? "Hinglish" : "English"}
            {active && ` · ${s.turns_left} turns left`}
          </p>
        </div>
        {s.status !== "evaluated" && (
          <button
            className="btn-ghost"
            onClick={end}
            disabled={busy !== null || !hasTraineeTurn}
            title={hasTraineeTurn ? undefined : "Say something first"}
          >
            {busy === "end"
              ? "Evaluating…"
              : s.status === "eval_failed"
                ? "Retry feedback"
                : "End & get feedback"}
          </button>
        )}
      </div>

      <ol className="card space-y-3" aria-live="polite">
        {s.messages.map((m) => (
          <li key={m.id} className={`flex ${m.role === "trainee" ? "justify-end" : ""}`}>
            <p
              className={`max-w-[80%] rounded-2xl px-4 py-2 whitespace-pre-wrap ${
                m.role === "trainee"
                  ? "rounded-br-sm bg-teal-700 text-white"
                  : "rounded-bl-sm bg-stone-100 text-stone-900"
              }`}
            >
              <span className="sr-only">{m.role === "trainee" ? "You: " : `${s.persona.name}: `}</span>
              {m.content}
            </p>
          </li>
        ))}
        {busy === "send" && (
          <li className="animate-pulse text-sm text-stone-500">{s.persona.name} is typing…</li>
        )}
        <div ref={bottom} />
      </ol>

      {error && <ErrorBox error={error} />}

      {active && (
        <form onSubmit={send} className="flex items-end gap-2">
          <label className="sr-only" htmlFor="reply">
            Your reply
          </label>
          <textarea
            id="reply"
            className="input min-h-12 resize-y"
            rows={2}
            maxLength={MAX_CHARS}
            value={draft}
            placeholder="Type your response…"
            onChange={(e) => setDraft(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                e.currentTarget.form?.requestSubmit();
              }
            }}
            disabled={busy !== null}
          />
          <button className="btn-primary" disabled={busy !== null || !draft.trim()}>
            Send
          </button>
        </form>
      )}

      {s.evaluation && <Feedback evaluation={s.evaluation} />}
    </div>
  );
}
