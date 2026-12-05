"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth";

export default function Home() {
  const { user } = useAuth();

  return (
    <div className="space-y-8 py-6">
      <section className="space-y-4">
        <p className="font-medium text-amber-600">For community mental-health workers</p>
        <h1 className="text-4xl font-bold leading-tight text-stone-900 sm:text-5xl">
          Learn to listen well. <br />
          Practise before it matters.
        </h1>
        <p className="max-w-2xl text-lg text-stone-600">
          Short lessons and quizzes, then role-play with an AI client. Supervisors can see
          how each trainee&apos;s skills are developing.
        </p>
        <div className="flex gap-3">
          {user ? (
            <Link href="/learn" className="btn-primary">
              Continue learning
            </Link>
          ) : (
            <>
              <Link href="/register" className="btn-primary">
                Create trainee account
              </Link>
              <Link href="/login" className="btn-ghost">
                Log in
              </Link>
            </>
          )}
        </div>
      </section>
      <p className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
        This is a portfolio demo and training simulator. It is not a clinical tool and must not
        be used with real clients. All people, personas and records are fictional.
      </p>
    </div>
  );
}
