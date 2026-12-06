"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { Feedback } from "@/components/Feedback";
import { ErrorBox, Loading } from "@/components/Status";
import { Transcript } from "@/components/Transcript";
import { api, ApiError, toApiError, useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import type { ChatMessage, SessionDetail } from "@/lib/types";

const MAX_CHARS = 1000;

export function SessionView() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const user = useRequireUser(["trainee"]);
  const t = useTranslations();
  const loaded = useApi<SessionDetail>(user ? `/roleplay/sessions/${sessionId}` : null);
  const [local, setLocal] = useState<SessionDetail | null>(null);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState<"send" | "end" | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const bottom = useRef<HTMLLIElement>(null);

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
        {t("session.back")}
      </Link>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">
            {t("session.title", { name: s.persona.name, age: s.persona.age })}
          </h1>
          <p className="text-sm text-stone-500">
            {t("session.meta", { language: t(`languages.${s.language}`) })}
            {active && t("session.turnsLeft", { count: s.turns_left })}
          </p>
        </div>
        {s.status !== "evaluated" && (
          <button
            className="btn-ghost"
            onClick={end}
            disabled={busy !== null || !hasTraineeTurn}
            title={hasTraineeTurn ? undefined : t("session.sayFirst")}
          >
            {busy === "end"
              ? t("session.evaluating")
              : s.status === "eval_failed"
                ? t("session.retryFeedback")
                : t("session.end")}
          </button>
        )}
      </div>

      <Transcript messages={s.messages} clientName={s.persona.name}>
        {busy === "send" && (
          <li className="animate-pulse text-sm text-stone-500">
            {t("session.typing", { name: s.persona.name })}
          </li>
        )}
        <li ref={bottom} aria-hidden />
      </Transcript>

      {error && <ErrorBox error={error} />}

      {active && (
        <form onSubmit={send} className="flex items-end gap-2">
          <label className="sr-only" htmlFor="reply">
            {t("session.yourReply")}
          </label>
          <textarea
            id="reply"
            className="input min-h-12 resize-y"
            rows={2}
            maxLength={MAX_CHARS}
            value={draft}
            placeholder={t("session.placeholder")}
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
            {t("session.send")}
          </button>
        </form>
      )}

      {s.evaluation && <Feedback evaluation={s.evaluation} />}
    </div>
  );
}
