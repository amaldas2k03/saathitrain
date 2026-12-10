"use client";

import { useFormatter, useTranslations } from "next-intl";
import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense } from "react";
import { Feedback } from "@/components/Feedback";
import { ErrorBox, Loading } from "@/components/Status";
import { Transcript } from "@/components/Transcript";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import type { SupervisorSessionDetail } from "@/lib/types";

export default function SupervisorSessionPage() {
  return (
    <Suspense fallback={<Loading />}>
      <SessionReview />
    </Suspense>
  );
}

function SessionReview() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const user = useRequireUser(["supervisor", "admin"]);
  const t = useTranslations();
  const format = useFormatter();
  const { data: s, error, reload } = useApi<SupervisorSessionDetail>(
    user ? `/supervisor/sessions/${sessionId}` : null,
  );

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!s) return <Loading />;

  return (
    <div className="space-y-6">
      <Link
        href={`/supervisor/trainees/${s.trainee.id}`}
        className="text-sm text-accent hover:underline"
      >
        ← {s.trainee.full_name}
      </Link>
      <div>
        <h1 className="text-2xl font-bold">
          {t("supervisor.reviewTitle", {
            trainee: s.trainee.full_name,
            persona: s.persona.name,
            age: s.persona.age,
          })}
        </h1>
        <p className="text-sm text-text-muted">
          {t("supervisor.reviewMeta", {
            date: format.dateTime(new Date(s.started_at), { dateStyle: "medium", timeStyle: "short" }),
            language: t(`languages.${s.language}`),
            count: s.messages.length,
          })}
        </p>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="space-y-2">
          <h2 className="text-lg font-semibold">{t("supervisor.transcript")}</h2>
          <Transcript
            messages={s.messages}
            clientName={s.persona.name}
            traineeLabel={s.trainee.full_name}
          />
        </section>
        <div>
          {s.evaluation ? (
            <Feedback evaluation={s.evaluation} />
          ) : (
            <p className="card text-text-muted">{t("supervisor.notEvaluated")}</p>
          )}
        </div>
      </div>
    </div>
  );
}
