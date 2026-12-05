"use client";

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
  const { data: s, error, reload } = useApi<SupervisorSessionDetail>(
    user ? `/supervisor/sessions/${sessionId}` : null,
  );

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!s) return <Loading />;

  return (
    <div className="space-y-6">
      <Link
        href={`/supervisor/trainees/${s.trainee.id}`}
        className="text-sm text-teal-700 hover:underline"
      >
        ← {s.trainee.full_name}
      </Link>
      <div>
        <h1 className="text-2xl font-bold">
          {s.trainee.full_name} with {s.persona.name}, {s.persona.age}
        </h1>
        <p className="text-sm text-stone-500">
          {new Date(s.started_at).toLocaleString()} ·{" "}
          {s.language === "hinglish" ? "Hinglish" : "English"} · {s.messages.length} messages
        </p>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="space-y-2">
          <h2 className="text-lg font-semibold">Transcript</h2>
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
            <p className="card text-stone-500">Not evaluated yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}
