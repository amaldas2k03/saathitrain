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
import { usePick } from "@/lib/i18n";
import type { ChatMessage, SessionDetail } from "@/lib/types";

const MAX_CHARS = 1000;
// shortcut: mirrors backend settings.max_turns (40); expose it on SessionDetail if it becomes configurable per deploy.
const MAX_TURNS = 40;

export function SessionView() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const user = useRequireUser(["trainee"]);
  const t = useTranslations();
  const pick = usePick();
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
      {/* Full-bleed panel on phones, a card from sm up. */}
      <header className="-mx-4 -mt-8 space-y-4 border-b border-border bg-surface px-4 pt-2 pb-5 sm:mx-0 sm:mt-0 sm:rounded-2xl sm:border sm:p-6">
        <Link
          href="/practice"
          className="inline-flex min-h-11 items-center text-sm font-medium text-accent hover:underline"
        >
          {t("session.back")}
        </Link>
        <div className="flex items-center gap-3">
          <span
            aria-hidden
            className="flex size-12 shrink-0 items-center justify-center rounded-full bg-accent-soft text-lg font-semibold text-accent"
          >
            {s.persona.name[0]}
          </span>
          <div className="min-w-0">
            <h1 className="text-xl font-semibold">
              {t("session.title", { name: s.persona.name, age: s.persona.age })}
            </h1>
            <p className="text-sm text-text-muted">{pick(s.persona.summary)}</p>
          </div>
        </div>
        <ul className="flex flex-wrap gap-2 text-xs text-text-muted">
          {[
            t(`difficulty.${s.persona.difficulty as 1 | 2 | 3}`),
            t(`languages.${s.language}`),
          ].map((chip) => (
            <li key={chip} className="rounded-full bg-surface-muted px-2.5 py-1">
              {chip}
            </li>
          ))}
        </ul>
        {active && (
          <div className="space-y-1.5">
            <p className="flex justify-between text-sm">
              <span className="text-text-muted">{t("session.turnsLabel")}</span>
              <span className="font-medium">
                {t("session.turnsCount", { left: s.turns_left, total: MAX_TURNS })}
              </span>
            </p>
            <div aria-hidden className="h-1.5 rounded-full bg-surface-muted">
              <div
                className="h-full rounded-full bg-accent"
                style={{ width: `${(s.turns_left / MAX_TURNS) * 100}%` }}
              />
            </div>
          </div>
        )}
        {s.status !== "evaluated" && (
          <div>
            <button
              className="btn-ghost w-full sm:w-auto"
              onClick={end}
              disabled={busy !== null || !hasTraineeTurn}
              aria-describedby={hasTraineeTurn ? undefined : "say-first"}
            >
              {busy === "end"
                ? t("session.evaluating")
                : s.status === "eval_failed"
                  ? t("session.retryFeedback")
                  : t("session.end")}
            </button>
            {/* A title tooltip never shows on touch screens, so the hint is visible text. */}
            {!hasTraineeTurn && (
              <p id="say-first" className="mt-2 text-sm text-text-muted">
                {t("session.sayFirst")}
              </p>
            )}
          </div>
        )}
      </header>

      {s.evaluation ? (
        <>
          {/* Feedback first: on a phone the trainee should not scroll past the whole chat. */}
          <Feedback evaluation={s.evaluation} />
          <details className="group rounded-2xl border border-border bg-surface">
            <summary className="flex min-h-13 cursor-pointer list-none items-center justify-between gap-2 px-4 py-3 font-medium [&::-webkit-details-marker]:hidden">
              {t("feedback.viewTranscript", { count: s.messages.length })}
              <svg
                aria-hidden
                width={20}
                height={20}
                viewBox="0 0 20 20"
                fill="none"
                stroke="currentColor"
                strokeWidth={1.75}
                strokeLinecap="round"
                strokeLinejoin="round"
                className="shrink-0 transition group-open:rotate-90"
              >
                <path d="M7.5 4.5 13 10l-5.5 5.5" />
              </svg>
            </summary>
            <div className="border-t border-border p-4">
              <Transcript messages={s.messages} clientName={s.persona.name} />
            </div>
          </details>
          <Link href="/practice" className="btn-primary w-full sm:w-auto">
            {t("feedback.newSession")}
          </Link>
        </>
      ) : (
        <>
          <p className="mx-auto w-fit rounded-full bg-surface-muted px-3 py-1 text-center text-xs text-text-muted">
            {t("session.aiNote")}
          </p>
          <Transcript messages={s.messages} clientName={s.persona.name}>
            {busy === "send" && (
              <li className="animate-pulse text-sm text-text-muted">
                {t("session.typing", { name: s.persona.name })}
              </li>
            )}
            <li ref={bottom} aria-hidden />
          </Transcript>
        </>
      )}

      {error && <ErrorBox error={error} />}

      {active && (
        <form
          onSubmit={send}
          className="sticky bottom-0 -mx-4 flex items-end gap-2 border-t border-border bg-surface px-4 py-3 sm:mx-0 sm:rounded-2xl sm:border"
        >
          <label className="sr-only" htmlFor="reply">
            {t("session.yourReply")}
          </label>
          <textarea
            id="reply"
            className="input max-h-40 resize-none field-sizing-content"
            rows={1}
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
    </div>
  );
}
