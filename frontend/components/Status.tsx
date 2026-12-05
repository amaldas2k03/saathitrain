import type { ApiError } from "@/lib/api";

export function Loading() {
  return <p className="animate-pulse text-stone-500">Loading…</p>;
}

export function ErrorBox({ error, onRetry }: { error: ApiError; onRetry?: () => void }) {
  return (
    <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-800">
      <p>{error.message}</p>
      {onRetry && (
        <button className="mt-2 underline" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}
