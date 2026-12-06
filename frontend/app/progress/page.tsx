"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { ProfileView } from "@/components/ProfileView";
import { ErrorBox, Loading } from "@/components/Status";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import type { CompetencyProfile } from "@/lib/types";

export default function ProgressPage() {
  const user = useRequireUser(["trainee"]);
  const router = useRouter();
  const t = useTranslations("profile");
  const { data, error, reload } = useApi<CompetencyProfile>(user ? "/me/competencies" : null);

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <Loading />;

  const href = (id: number) => `/practice/${id}`;
  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">{t("myProgress")}</h1>
      <ProfileView profile={data} sessionHref={href} onSelectSession={(id) => router.push(href(id))} />
    </div>
  );
}
