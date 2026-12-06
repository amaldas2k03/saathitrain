import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api, ApiError, API_URL, toApiError } from "./api";

const store = new Map<string, string>();

beforeEach(() => {
  store.clear();
  vi.stubGlobal("localStorage", {
    getItem: (k: string) => store.get(k) ?? null,
    setItem: (k: string, v: string) => store.set(k, v),
    removeItem: (k: string) => store.delete(k),
  });
});
afterEach(() => vi.unstubAllGlobals());

function mockFetch(status: number, body?: unknown) {
  const fn = vi.fn(async () =>
    body === undefined
      ? new Response(null, { status })
      : new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } }),
  );
  vi.stubGlobal("fetch", fn);
  return fn;
}

describe("api", () => {
  it("sends JSON with the bearer token and parses the response", async () => {
    store.set("saathi_token", "tok");
    const fetch = mockFetch(200, { ok: 1 });
    await expect(api("/x", { method: "POST", json: { a: 1 } })).resolves.toEqual({ ok: 1 });

    const [url, init] = fetch.mock.calls[0] as unknown as [string, RequestInit];
    const headers = new Headers(init.headers);
    expect(url).toBe(`${API_URL}/x`);
    expect(headers.get("Authorization")).toBe("Bearer tok");
    expect(headers.get("Content-Type")).toBe("application/json");
    expect(init.body).toBe('{"a":1}');
  });

  it("omits auth and body when there is no token or payload", async () => {
    const fetch = mockFetch(204);
    await expect(api("/y")).resolves.toBeUndefined();
    const [, init] = fetch.mock.calls[0] as unknown as [string, RequestInit];
    expect(new Headers(init.headers).has("Authorization")).toBe(false);
    expect(init.body).toBeUndefined();
  });

  it("surfaces FastAPI error details", async () => {
    mockFetch(409, { detail: "Session has ended" });
    await expect(api("/z")).rejects.toMatchObject({ status: 409, message: "Session has ended" });

    mockFetch(422, { detail: [{ msg: "String should have at least 1 character" }] });
    await expect(api("/z")).rejects.toMatchObject({
      status: 422,
      message: "String should have at least 1 character",
    });

    mockFetch(500);
    await expect(api("/z")).rejects.toMatchObject({ status: 500, message: "Request failed" });
  });
});

describe("toApiError", () => {
  it("keeps ApiErrors and maps anything else to a network error (status 0)", () => {
    const e = new ApiError(404, "nope");
    expect(toApiError(e)).toBe(e);
    expect(toApiError(new TypeError("Failed to fetch"))).toMatchObject({ status: 0 });
  });
});
