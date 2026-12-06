"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useParams } from "next/navigation";
import Markdown from "react-markdown";
import { ErrorBox, Loading } from "@/components/Status";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import { usePick } from "@/lib/i18n";
import type { Lesson, ModuleDetail } from "@/lib/types";

export function LessonView() {
  const { moduleId, lessonId } = useParams<{ moduleId: string; lessonId: string }>();
  const user = useRequireUser();
  const t = useTranslations("learn");
  const pick = usePick();
  const lesson = useApi<Lesson>(user ? `/lessons/${lessonId}` : null);
  const mod = useApi<ModuleDetail>(user ? `/modules/${moduleId}` : null);

  const error = lesson.error ?? mod.error;
  if (error) return <ErrorBox error={error} onRetry={lesson.reload} />;
  if (!lesson.data || !mod.data) return <Loading />;

  const lessons = mod.data.lessons;
  const idx = lessons.findIndex((l) => l.id === lesson.data!.id);
  const prev = lessons[idx - 1];
  const next = lessons[idx + 1];
  const base = `/learn/${moduleId}`;

  return (
    <div className="space-y-6">
      <Link href={base} className="text-sm text-teal-700 hover:underline">
        ← {pick(mod.data.title)}
      </Link>
      <p className="text-sm text-stone-500">
        {t("lessonOf", { n: idx + 1, total: lessons.length })}
      </p>
      <article className="lesson card px-6 py-8 sm:px-10">
        <Markdown>{pick(lesson.data.body_md)}</Markdown>
      </article>
      <nav className="flex justify-between gap-4">
        {prev ? (
          <Link href={`${base}/lessons/${prev.id}`} className="btn-ghost">
            ← {pick(prev.title)}
          </Link>
        ) : (
          <span />
        )}
        {next ? (
          <Link href={`${base}/lessons/${next.id}`} className="btn-primary">
            {pick(next.title)} →
          </Link>
        ) : (
          <Link href={`${base}/quiz`} className="btn-primary">
            {t("takeQuizNext")}
          </Link>
        )}
      </nav>
    </div>
  );
}
