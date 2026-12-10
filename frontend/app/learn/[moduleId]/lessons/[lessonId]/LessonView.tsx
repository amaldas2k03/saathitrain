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
      <Link
        href={base}
        className="inline-flex min-h-11 items-center text-sm font-medium text-accent hover:underline"
      >
        ← {pick(mod.data.title)}
      </Link>
      <div className="space-y-2">
        <p className="text-sm font-medium text-text-muted">
          {t("lessonOf", { n: idx + 1, total: lessons.length })}
        </p>
        <div className="flex gap-1" aria-hidden>
          {lessons.map((l, i) => (
            <span key={l.id} className={`h-1.5 flex-1 rounded-full ${i <= idx ? "bg-accent" : "bg-surface-muted"}`} />
          ))}
        </div>
      </div>
      <article className="lesson card px-5 py-6 sm:px-10 sm:py-8">
        <Markdown>{pick(lesson.data.body_md)}</Markdown>
      </article>
      {/* Stacked on phones so long (Hindi) lesson titles never squeeze side by side; next comes first. */}
      <nav className="flex flex-col gap-2 sm:flex-row-reverse sm:justify-between">
        {next ? (
          <Link href={`${base}/lessons/${next.id}`} className="btn-primary text-center">
            {t("nextLesson", { title: pick(next.title) })}
          </Link>
        ) : (
          <Link href={`${base}/quiz`} className="btn-primary">
            {t("takeQuizNext")}
          </Link>
        )}
        {prev && (
          <Link href={`${base}/lessons/${prev.id}`} className="btn-ghost text-center">
            {t("prevLesson", { title: pick(prev.title) })}
          </Link>
        )}
      </nav>
    </div>
  );
}
