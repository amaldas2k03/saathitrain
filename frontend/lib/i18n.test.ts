import { describe, expect, it } from "vitest";
import en from "@/messages/en.json";
import hi from "@/messages/hi.json";
import { pick } from "./l10n";

type Tree = { [k: string]: string | Tree };

function flatten(tree: Tree, prefix = ""): Record<string, string> {
  return Object.entries(tree).reduce<Record<string, string>>((acc, [k, v]) => {
    const key = prefix ? `${prefix}.${k}` : k;
    return typeof v === "string" ? { ...acc, [key]: v } : { ...acc, ...flatten(v, key) };
  }, {});
}

// Top-level ICU argument names, e.g. "{count, plural, ...}" -> "count".
const args = (msg: string) => [...msg.matchAll(/\{(\w+)[,}]/g)].map((m) => m[1]).sort();

describe("message catalogues", () => {
  const flatEn = flatten(en);
  const flatHi = flatten(hi);

  it("Hindi has exactly the English keys", () => {
    expect(Object.keys(flatHi).sort()).toEqual(Object.keys(flatEn).sort());
  });

  it("every translation uses the same placeholders", () => {
    for (const key of Object.keys(flatEn)) {
      expect(args(flatHi[key]), key).toEqual(args(flatEn[key]));
    }
  });

  it("no translation is empty", () => {
    expect(Object.entries(flatHi).filter(([, v]) => !v.trim())).toEqual([]);
  });
});

describe("pick", () => {
  it("returns the requested language, falling back to English", () => {
    expect(pick({ en: "Hello", hi: "नमस्ते" }, "hi")).toBe("नमस्ते");
    expect(pick({ en: "Hello", hi: "" }, "hi")).toBe("Hello");
    expect(pick({ en: "Hello", hi: "नमस्ते" })).toBe("Hello");
  });
});
