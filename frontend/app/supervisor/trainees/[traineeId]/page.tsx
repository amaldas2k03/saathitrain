"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { Suspense } from "react";
import { ProfileView } from "@/components/ProfileView";
import { ErrorBox, Loading } from "@/components/Status";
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
  const { data, error, reload } = useApi<CompetencyProfile>(
    user ? `/supervisor/trainees/${traineeId}/competencies` : null,
  );

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <Loading />;

  const href = (id: number) => `/supervisor/sessions/${id}`;
  return (
    <div className="space-y-6">
      <Link href="/supervisor" className="text-sm text-teal-700 hover:underline">
        {t("backToCohort")}
      </Link>
      <h1 className="text-3xl font-bold">{data.full_name}</h1>
      <ProfileView profile={data} sessionHref={href} onSelectSession={(id) => router.push(href(id))} />
    </div>
  );
}
