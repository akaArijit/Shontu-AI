"use client";

import { formatPercent } from "@/lib/format";
import type { BenchmarkGraphFolio } from "@/lib/types";

interface Props {
  folios: BenchmarkGraphFolio[];
  limit?: number;
}

function LeaderboardItem({
  folio,
  rank,
  tone,
}: {
  folio: BenchmarkGraphFolio;
  rank: number;
  tone: "green" | "red";
}) {
  const diff = folio.benchmark_difference;
  const diffStr = diff !== null ? formatPercent(diff) : "—";

  return (
    <button
      type="button"
      className="flex w-full items-center gap-2 rounded-lg border border-warm-100/10 bg-parchment-50/[0.03] px-3 py-2 text-left transition-colors hover:bg-parchment-50/[0.07]"
      aria-label={`${folio.client_name}, ${folio.scheme_name}, ${diffStr}`}
    >
      <span className="shrink-0 w-5 text-center text-[11px] font-mono font-semibold text-parchment-500">
        #{rank}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate text-[11px] font-medium text-parchment-200">
          {folio.client_name}
        </span>
        <span className="block truncate text-[10px] text-parchment-400">
          {folio.scheme_name}
        </span>
      </span>
      <span
        className={`shrink-0 font-mono font-semibold tabular-nums text-sm ${
          tone === "green" ? "text-emerald-300" : "text-rose-300"
        }`}
      >
        {diffStr}
      </span>
    </button>
  );
}

export default function FolioLeaderboard({ folios, limit = 5 }: Props) {
  // Filter to only folios with available comparisons
  const comparableFolios = folios.filter(
    (f) =>
      f.benchmark_comparison_status === "ahead" ||
      f.benchmark_comparison_status === "behind" ||
      f.benchmark_comparison_status === "in_line"
  );

  const ahead = [...comparableFolios]
    .filter((f) => (f.benchmark_difference ?? 0) > 0)
    .sort((a, b) => (b.benchmark_difference ?? 0) - (a.benchmark_difference ?? 0))
    .slice(0, limit);

  const behind = [...comparableFolios]
    .filter((f) => (f.benchmark_difference ?? 0) < 0)
    .sort((a, b) => (a.benchmark_difference ?? 0) - (b.benchmark_difference ?? 0))
    .slice(0, limit);

  if (ahead.length === 0 && behind.length === 0) {
    return (
      <div className="panel p-4 text-center text-parchment-400 text-sm">
        No benchmark comparisons available yet.
        <p className="mt-1 text-[11px]">
          Review mappings and import benchmark levels on Benchmark Data.
        </p>
      </div>
    );
  }

  return (
    <div className="panel p-4 space-y-4">
      <div className="flex items-center justify-between">
        <p className="eyebrow">Folio leaderboard</p>
        <span className="text-[10px] text-parchment-500">
          Based on reviewed mappings with local benchmark levels
        </span>
      </div>

      {ahead.length > 0 && (
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            <p className="text-xs font-semibold text-emerald-300 uppercase tracking-[0.1em]">
              Most ahead of benchmark
            </p>
          </div>
          <div className="space-y-1.5">
            {ahead.map((folio, index) => (
              <LeaderboardItem key={folio.id} folio={folio} rank={index + 1} tone="green" />
            ))}
          </div>
        </div>
      )}

      {behind.length > 0 && (
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-rose-400" />
            <p className="text-xs font-semibold text-rose-300 uppercase tracking-[0.1em]">
              Most behind benchmark
            </p>
          </div>
          <div className="space-y-1.5">
            {behind.map((folio, index) => (
              <LeaderboardItem key={folio.id} folio={folio} rank={index + 1} tone="red" />
            ))}
          </div>
        </div>
      )}

      {(ahead.length === 0 || behind.length === 0) && (
        <p className="text-[11px] text-parchment-500 text-center pt-2 border-t border-warm-100/10">
          {ahead.length === 0
            ? "No folios ahead of benchmark yet."
            : "No folios behind benchmark yet."}
        </p>
      )}
    </div>
  );
}