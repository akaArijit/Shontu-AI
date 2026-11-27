"use client";

import { formatPercent } from "@/lib/format";
import type { BenchmarkGraphCluster } from "@/lib/types";

interface Props {
  clusters: BenchmarkGraphCluster[];
  activeBenchmark: string | null;
  onSelectBenchmark: (benchmarkId: string) => void;
}

function StatPill({
  label,
  value,
  tone = "text-parchment-300",
}: {
  label: string;
  value: string | number;
  tone?: string;
}) {
  return (
    <div className="flex items-baseline gap-1">
      <span className="text-[10px] font-medium uppercase tracking-[0.1em] text-parchment-500">
        {label}
      </span>
      <span className={`text-sm font-semibold tabular-nums ${tone}`}>{value}</span>
    </div>
  );
}

export default function BenchmarkHealthCards({
  clusters,
  activeBenchmark,
  onSelectBenchmark,
}: Props) {
  const clustersWithFolios = clusters.filter((c) => c.stats.folio_count > 0);
  const emptyClusters = clusters.filter((c) => c.stats.folio_count === 0);

  return (
    <section className="panel mb-4 p-4" aria-label="Benchmark health overview">
      <div className="flex items-center justify-between mb-3">
        <p className="eyebrow">Benchmark health</p>
        <span className="text-[11px] text-parchment-500">
          {clustersWithFolios.length} of {clusters.length} benchmarks have folios
        </span>
      </div>

      <div className="flex flex-wrap gap-2.5 overflow-x-auto pb-2">
        {clustersWithFolios.map((cluster) => {
          const stats = cluster.stats;
          const avgDiff = stats.average_difference;
          const avgTone =
            avgDiff === null
              ? "text-parchment-300"
              : avgDiff > 0
                ? "text-emerald-300"
                : avgDiff < 0
                  ? "text-rose-300"
                  : "text-parchment-200";

          const isActive = activeBenchmark === cluster.id;

          return (
            <button
              key={cluster.id}
              type="button"
              onClick={() => onSelectBenchmark(cluster.id)}
              className={`relative flex-shrink-0 flex flex-col gap-2 px-4 py-3 min-w-[180px] max-w-[240px] transition-all duration-150 ${
                isActive
                  ? "ring-2 ring-copper-400/50 bg-copper-400/5"
                  : "hover:bg-parchment-50/5 hover:ring-1 hover:ring-copper-400/20"
              } rounded-xl border ${
                isActive ? "border-copper-400/30" : "border-warm-100/10"
              } cursor-pointer`}
              aria-pressed={isActive}
              aria-current={isActive ? "true" : "false"}
              title={isActive ? "Active filter · click to clear" : "Click to filter graph to this benchmark"}
            >
              <div className="flex items-center gap-2">
                <span
                  className="h-2.5 w-2.5 shrink-0 rounded-full bg-[#433229] ring-1.5 ring-copper-400/50"
                  aria-hidden="true"
                />
                <span className="font-medium text-sm text-parchment-100 truncate">
                  {cluster.name}
                </span>
                {isActive && (
                  <span
                    className="ml-auto shrink-0 rounded-full bg-copper-400/15 px-1.5 py-0.5 text-[10px] font-semibold text-copper-200 ring-1 ring-inset ring-copper-400/30"
                  >
                    Active
                  </span>
                )}
              </div>

              <div className="grid grid-cols-3 gap-1.5 text-[11px]">
                <StatPill label="Folios" value={stats.folio_count.toLocaleString("en-IN")} />
                <StatPill
                  label="Ahead"
                  value={stats.ahead.toLocaleString("en-IN")}
                  tone="text-emerald-300"
                />
                <StatPill
                  label="Behind"
                  value={stats.behind.toLocaleString("en-IN")}
                  tone="text-rose-300"
                />
                <StatPill
                  label="In line"
                  value={stats.in_line.toLocaleString("en-IN")}
                  tone="text-amber-300"
                />
                <StatPill
                  label="Data N/A"
                  value={stats.data_not_available.toLocaleString("en-IN")}
                  tone="text-parchment-400"
                />
                <StatPill
                  label="No Valuation"
                  value={stats.no_valuation.toLocaleString("en-IN")}
                  tone="text-amber-300"
                />
                <StatPill
                  label="Insuff. History"
                  value={stats.insufficient_history.toLocaleString("en-IN")}
                  tone="text-amber-300"
                />
                <StatPill
                  label="Avg diff"
                  value={formatPercent(avgDiff)}
                  tone={avgTone}
                />
              </div>

              {stats.missing_folio_aum > 0 && (
                <div className="pt-1 border-t border-warm-100/10">
                  <StatPill
                    label="Missing AUM"
                    value={stats.missing_folio_aum.toLocaleString("en-IN")}
                    tone="text-rose-300"
                  />
                </div>
              )}
            </button>
          );
        })}

        {emptyClusters.length > 0 && (
          <div
            className="flex-shrink-0 flex flex-col gap-2 px-4 py-3 min-w-[180px] max-w-[240px] rounded-xl border border-warm-100/10 bg-parchment-50/5 opacity-50"
            aria-label="Empty benchmarks"
          >
            <div className="flex items-center gap-2 text-parchment-500">
              <span className="h-2.5 w-2.5 shrink-0 rounded-full bg-parchment-500/30 ring-1 ring-parchment-500/20" />
              <span className="font-medium text-sm truncate">Empty benchmarks</span>
            </div>
            <p className="text-[11px] text-parchment-400">
              {emptyClusters.length} benchmark{emptyClusters.length > 1 ? "s" : ""} with no mapped folios
            </p>
            <div className="flex flex-wrap gap-1">
              {emptyClusters.slice(0, 5).map((c) => (
                <span
                  key={c.id}
                  className="rounded bg-parchment-50/10 px-1.5 py-0.5 text-[10px] text-parchment-400"
                >
                  {c.name}
                </span>
              ))}
              {emptyClusters.length > 5 && (
                <span className="rounded bg-parchment-50/10 px-1.5 py-0.5 text-[10px] text-parchment-400">
                  +{emptyClusters.length - 5} more
                </span>
              )}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}