"use client";

import { useTranslations } from "next-intl";
import { ErrorBox, Loading } from "@/components/Status";
import { useApi } from "@/lib/api";
import { useRequireUser } from "@/lib/auth";
import type { UsageRow } from "@/lib/types";

export default function UsagePage() {
  const user = useRequireUser(["admin"]);
  const t = useTranslations("usage");
  const { data, error, reload } = useApi<UsageRow[]>(user ? "/admin/llm-usage?days=30" : null);

  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <Loading />;

  const total = (k: "calls" | "failures" | "prompt_tokens" | "completion_tokens") =>
    data.reduce((sum, r) => sum + r[k], 0);
  const n = (x: number) => x.toLocaleString();

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">{t("title")}</h1>
      <dl className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {(
          [
            [t("calls"), total("calls")],
            [t("failures"), total("failures")],
            [t("promptTokens"), total("prompt_tokens")],
            [t("completionTokens"), total("completion_tokens")],
          ] as const
        ).map(([label, value]) => (
          <div key={label} className="card">
            <dt className="text-sm text-stone-500">{label}</dt>
            <dd className="text-2xl font-bold">{n(value)}</dd>
          </div>
        ))}
      </dl>
      <div className="card overflow-x-auto p-0">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-stone-200 bg-stone-50 text-stone-600">
            <tr>
              {(
                [
                  "day",
                  "provider",
                  "purpose",
                  "calls",
                  "failures",
                  "prompt",
                  "completion",
                  "latency",
                ] as const
              ).map(
                (h) => (
                  <th key={h} scope="col" className="px-3 py-2 font-medium">
                    {t(h)}
                  </th>
                ),
              )}
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100">
            {data.map((r) => (
              <tr key={`${r.day}-${r.provider}-${r.purpose}`}>
                <td className="px-3 py-2">{r.day}</td>
                <td className="px-3 py-2">{r.provider}</td>
                <td className="px-3 py-2">{r.purpose}</td>
                <td className="px-3 py-2">{n(r.calls)}</td>
                <td className="px-3 py-2">{n(r.failures)}</td>
                <td className="px-3 py-2">{n(r.prompt_tokens)}</td>
                <td className="px-3 py-2">{n(r.completion_tokens)}</td>
                <td className="px-3 py-2">{n(r.avg_latency_ms)} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
        {data.length === 0 && <p className="p-5 text-stone-500">{t("none")}</p>}
      </div>
    </div>
  );
}
