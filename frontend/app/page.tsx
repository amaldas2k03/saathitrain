"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useAuth } from "@/lib/auth";

export default function Home() {
  const { user } = useAuth();
  const t = useTranslations("home");

  return (
    <div className="space-y-8 py-6">
      <section className="space-y-4">
        <p className="font-medium text-accent">{t("eyebrow")}</p>
        <h1 className="text-4xl font-bold leading-tight text-text sm:text-5xl">
          {t("title1")} <br />
          {t("title2")}
        </h1>
        <p className="max-w-2xl text-lg text-text-muted">{t("intro")}</p>
        <div className="flex gap-3">
          {user ? (
            <Link href={user.role === "trainee" ? "/learn" : "/supervisor"} className="btn-primary">
              {t("continue")}
            </Link>
          ) : (
            <>
              <Link href="/register" className="btn-primary">
                {t("createAccount")}
              </Link>
              <Link href="/login" className="btn-ghost">
                {t("logIn")}
              </Link>
            </>
          )}
        </div>
      </section>
      <p className="rounded-xl border border-border bg-surface-muted p-4 text-sm text-text">
        {t("disclaimer")}
      </p>
    </div>
  );
}
