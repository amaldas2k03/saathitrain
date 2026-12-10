"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { useAuth } from "@/lib/auth";

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const { login, register } = useAuth();
  const router = useRouter();
  const t = useTranslations("auth");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const email = String(f.get("email"));
    const password = String(f.get("password"));
    setBusy(true);
    setError(null);
    try {
      const user =
        mode === "login"
          ? await login(email, password)
          : await register(email, password, String(f.get("full_name")));
      router.push(user.role === "trainee" ? "/learn" : "/supervisor");
    } catch (err) {
      setError(err instanceof Error ? err.message : t("genericError"));
      setBusy(false);
    }
  }

  const isLogin = mode === "login";
  return (
    <div className="mx-auto max-w-sm">
      <h1 className="mb-6 text-3xl font-bold">{isLogin ? t("welcomeBack") : t("join")}</h1>
      <form onSubmit={onSubmit} className="card space-y-4">
        {!isLogin && (
          <label className="block space-y-1">
            <span className="text-sm font-medium">{t("fullName")}</span>
            <input name="full_name" required maxLength={120} className="input" />
          </label>
        )}
        <label className="block space-y-1">
          <span className="text-sm font-medium">{t("email")}</span>
          <input name="email" type="email" required autoComplete="email" className="input" />
        </label>
        <label className="block space-y-1">
          <span className="text-sm font-medium">{t("password")}</span>
          <input
            name="password"
            type="password"
            required
            minLength={isLogin ? undefined : 8}
            autoComplete={isLogin ? "current-password" : "new-password"}
            className="input"
          />
        </label>
        {error && (
          <p role="alert" className="text-sm text-score-low">
            {error}
          </p>
        )}
        <button className="btn-primary w-full" disabled={busy}>
          {busy ? t("wait") : isLogin ? t("logIn") : t("createAccount")}
        </button>
      </form>
      <p className="mt-4 text-center text-sm text-text-muted">
        {isLogin ? t("newHere") : t("haveAccount")}{" "}
        <Link href={isLogin ? "/register" : "/login"} className="text-accent underline">
          {isLogin ? t("createLink") : t("logInLink")}
        </Link>
      </p>
    </div>
  );
}
