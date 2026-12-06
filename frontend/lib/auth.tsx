"use client";

import { useRouter } from "next/navigation";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, clearToken, getToken, setToken } from "./api";
import type { Role, TokenOut, User } from "./types";

type AuthState = {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (email: string, password: string, full_name: string) => Promise<User>;
  logout: () => void;
};

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (getToken() ? api<User>("/auth/me") : Promise.reject(new Error("no token")))
      .then(setUser)
      // Only drop the token when the server rejects it; offline/network errors keep it.
      .catch((e) => e instanceof ApiError && e.status === 401 && clearToken())
      .finally(() => setLoading(false));
  }, []);

  const accept = ({ access_token, user }: TokenOut) => {
    setToken(access_token);
    setUser(user);
    return user;
  };

  const value: AuthState = {
    user,
    loading,
    login: (email, password) =>
      api<TokenOut>("/auth/login", { method: "POST", json: { email, password } }).then(accept),
    register: (email, password, full_name) =>
      api<TokenOut>("/auth/register", {
        method: "POST",
        json: { email, password, full_name },
      }).then(accept),
    logout: () => {
      clearToken();
      setUser(null);
      // The offline cache holds this user's course progress; drop it on shared devices.
      if ("caches" in window) void caches.delete("saathi-api");
    },
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}

/** Redirects to /login when signed out (or to / when the role is not allowed). */
export function useRequireUser(roles?: Role[]) {
  const { user, loading } = useAuth();
  const router = useRouter();
  const allowed = !!user && (!roles || roles.includes(user.role));

  useEffect(() => {
    if (loading) return;
    if (!user) router.replace("/login");
    else if (!allowed) router.replace("/");
  }, [loading, user, allowed, router]);

  return allowed ? user : null;
}
