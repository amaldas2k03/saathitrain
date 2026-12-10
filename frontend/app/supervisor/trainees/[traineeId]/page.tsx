"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Suspense } from "react";
import { ProfileView } from "@/components/ProfileView";
import { ErrorBox, Loading } from "@/components/Status";
import { FlagBadge } from "@/components/ui";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import type { CompetencyProfile } from "@/lib/types";

export default function TraineePage() {
  return (
    <Suspense fallback={<Loading />}>
      <TraineeView />
    </Suspense>
  );
}

function TraineeView() {
  const { traineeId } = useParams<{ traineeId: string }>();
  const user = useRequireUser(["supervisor", "admin"]);
  const router = useRouter();
  const t = useTranslations("supervisor");
  const tProfile = useTranslations("profile");
  const { data, error, reload } = useApi<CompetencyProfile>(
    user ? `/supervisor/trainees/${traineeId}/competencies` : null,
  );

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <Loading />;

  const href = (id: number) => `/supervisor/sessions/${id}`;
  const flagged = data.trend.filter((s) => s.flagged).length;
  const initials = data.full_name
    .split(" ")
    .map((w) => w[0])
    .join("")
    .slice(0, 2);
  return (
    <div className="space-y-6">
      <Link
        href="/supervisor"
        className="inline-flex min-h-11 items-center text-sm font-medium text-accent hover:underline"
      >
        {t("backToCohort")}
      </Link>
      <div className="flex flex-wrap items-center gap-4">
        <span
          aria-hidden
          className="flex size-14 items-center justify-center rounded-full bg-accent-soft text-lg font-semibold text-accent"
        >
          {initials}
        </span>
        <h1 className="flex-1 text-3xl font-bold">{data.full_name}</h1>
        {flagged > 0 && (
          <FlagBadge>{tProfile("flaggedSessions", { count: flagged })}</FlagBadge>
        )}
      </div>
      <ProfileView profile={data} sessionHref={href} onSelectSession={(id) => router.push(href(id))} />
    </div>
  );
}
