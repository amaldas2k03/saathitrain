"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import type { ChatMessage } from "@/lib/types";

export function Transcript({
  messages,
  clientName,
  traineeLabel,
  children,
}: {
  messages: ChatMessage[];
  clientName: string;
  traineeLabel?: string;
  children?: ReactNode;
}) {
  const t = useTranslations("session");
  return (
    <ol className="space-y-3" aria-live="polite">
      {messages.map((m) => (
        <li key={m.id} className={`flex ${m.role === "trainee" ? "justify-end" : ""}`}>
          <p
            className={`max-w-[80%] rounded-2xl px-4 py-3 whitespace-pre-wrap ${
              m.role === "trainee"
                ? "rounded-br-sm bg-accent text-on-accent"
                : "rounded-bl-sm border border-border bg-surface text-text"
            }`}
          >
            <span className="sr-only">
              {m.role === "trainee" ? (traineeLabel ?? t("you")) : clientName}:{" "}
            </span>
            {m.content}
          </p>
        </li>
      ))}
      {children}
    </ol>
  );
}
