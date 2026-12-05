"use client";

import { useCallback, useEffect, useState } from "react";

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";
const TOKEN_KEY = "saathi_token";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t: string) => localStorage.setItem(TOKEN_KEY, t);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

type Init = Omit<RequestInit, "body"> & { json?: unknown };

export async function api<T>(path: string, { json, ...init }: Init = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (json !== undefined) headers.set("Content-Type", "application/json");

  const res = await fetch(API_URL + path, {
    ...init,
    headers,
    body: json === undefined ? undefined : JSON.stringify(json),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    // FastAPI 422s return a list of errors; show the first message.
    const detail = Array.isArray(data.detail) ? data.detail[0]?.msg : data.detail;
    throw new ApiError(res.status, typeof detail === "string" ? detail : "Request failed");
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

export const toApiError = (e: unknown) => (e instanceof ApiError ? e : new ApiError(0, "Network error"));

/** Fetch `path` on mount (and when it changes). Pass null to skip. */
export function useApi<T>(path: string | null) {
  const [state, setState] = useState<{ data: T | null; error: ApiError | null }>({
    data: null,
    error: null,
  });
  const [version, setVersion] = useState(0);

  useEffect(() => {
    if (!path) return;
    let stale = false;
    api<T>(path).then(
      (data) => !stale && setState({ data, error: null }),
      (e) => !stale && setState((s) => ({ ...s, error: toApiError(e) })),
    );
    return () => {
      stale = true;
    };
  }, [path, version]);

  const reload = useCallback(() => setVersion((v) => v + 1), []);
  return { ...state, reload };
}
