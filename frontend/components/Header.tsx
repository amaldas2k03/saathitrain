"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import type { Role } from "@/lib/types";

const NAV: Record<Role, [string, string][]> = {
  trainee: [
    ["/learn", "Learn"],
    ["/practice", "Practice"],
    ["/progress", "Progress"],
  ],
  supervisor: [
    ["/supervisor", "Dashboard"],
    ["/learn", "Courses"],
  ],
  admin: [
    ["/supervisor", "Dashboard"],
    ["/admin/usage", "LLM usage"],
    ["/learn", "Courses"],
  ],
};

export function Header() {
  const { user, logout } = useAuth();
  const router = useRouter();

  return (
    <header className="border-b border-stone-200 bg-white/80 backdrop-blur">
      <nav className="mx-auto flex max-w-4xl items-center gap-6 px-4 py-3">
        <Link href="/" className="text-xl font-bold text-teal-800">
          Saathi<span className="text-amber-500">Train</span>
        </Link>
        {user &&
          NAV[user.role].map(([href, label]) => (
            <Link key={href} href={href} className="text-stone-700 hover:text-teal-800">
              {label}
            </Link>
          ))}
        <div className="ml-auto flex items-center gap-3 text-sm">
          {user ? (
            <>
              <span className="hidden text-stone-600 sm:inline">
                {user.full_name} · <span className="capitalize">{user.role}</span>
              </span>
              <button
                className="btn-ghost py-1"
                onClick={() => {
                  logout();
                  router.push("/login");
                }}
              >
                Log out
              </button>
            </>
          ) : (
            <Link href="/login" className="btn-primary py-1">
              Log in
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
}
