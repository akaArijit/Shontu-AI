"use client";

import { useState, useMemo } from "react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Tooltip } from "@/components/ui/Tooltip";
import FolioDetailDialog from "@/components/FolioDetailDialog";
import { formatCurrency, formatPercent } from "@/lib/format";
import { performanceMeta } from "@/lib/review";
import type { BusinessReviewFolio } from "@/lib/types";

function mapTone(tone: "green" | "red" | "amber" | "slate"): "success" | "danger" | "warning" | "neutral" | "info" {
  if (tone === "green") return "success";
  if (tone === "red") return "danger";
  if (tone === "amber") return "warning";
  if (tone === "slate") return "neutral";
  return "info";
}

function benchmarkReturnLabel(row: BusinessReviewFolio): string {
  if (row.benchmark_return_type === "absolute") return "absolute return";
  if (row.benchmark_return_type === "xirr") return "XIRR";
  return "return / XIRR";
}

function statusNote(row: BusinessReviewFolio): string | null {
  if (row.performance === "needs_review") {
    return "Mapping or levels need review";
  }
  if (row.performance === "not_available") {
    return row.benchmark_comparison_note ?? "Comparison not available";
  }
  return null;
}

function getDifferenceClass(diff: number | null): string {
  if (diff === null) return "text-parchment-400";
  if (diff > 0) return "text-emerald-300";
  if (diff < 0) return "text-rose-300";
  return "text-parchment-200";
}

function getDifferenceLabel(diff: number | null): string {
  if (diff === null) return "Not available";
  if (diff > 0) return "Ahead of benchmark";
  if (diff < 0) return "Behind benchmark";
  return "In line with benchmark";
}

export default function BusinessReviewTable({
  rows,
  onClearFilters,
}: {
  rows: BusinessReviewFolio[];
  onClearFilters: () => void;
}) {
  const [selectedFolio, setSelectedFolio] = useState<BusinessReviewFolio | null>(null);
  const [sortConfig, setSortConfig] = useState<{ key: string; direction: "asc" | "desc" } | null>(null);

  if (rows.length === 0) {
    return (
      <Card>
        <CardContent className="p-10">
          <EmptyState
            icon={
              <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            }
            title="No folios match these filters"
            description="Clear the filters to see the full folio list, or raise the minimum current value threshold."
            action={{
              label: "Clear filters",
              onClick: onClearFilters,
              variant: "secondary",
            }}
          />
        </CardContent>
      </Card>
    );
  }

  const handleSort = (key: string) => {
    setSortConfig((current) => {
      if (current?.key === key) {
        return { key, direction: current.direction === "asc" ? "desc" : "asc" };
      }
      return { key, direction: "asc" };
    });
  };

  const sortedRows = useMemo(() => {
    if (!sortConfig) return rows;
    return [...rows].sort((a, b) => {
      const aVal = a[sortConfig.key as keyof BusinessReviewFolio];
      const bVal = b[sortConfig.key as keyof BusinessReviewFolio];
      if (aVal === null && bVal === null) return 0;
      if (aVal === null) return 1;
      if (bVal === null) return -1;
      const comparison = aVal < bVal ? -1 : aVal > bVal ? 1 : 0;
      return sortConfig.direction === "asc" ? comparison : -comparison;
    });
  }, [rows, sortConfig]);

  return (
    <>
      <Card>
        <CardHeader className="px-4 py-4">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <CardTitle className="text-base">Business review — folio performance</CardTitle>
              <CardDescription className="mt-1">
                {rows.length.toLocaleString("en-IN")} folios shown. Use the filters above to refine the view.
              </CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[1600px] border-collapse text-left text-sm">
              <thead className="border-y border-warm-100/10 bg-ink-800/85 text-[11px] uppercase tracking-[0.14em] text-parchment-400">
                <tr>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("client_name")}>
                    Client / folio
                    {sortConfig?.key === "client_name" && (
                      <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>
                    )}
                  </th>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("scheme_name")}>
                    Scheme
                    {sortConfig?.key === "scheme_name" && (
                      <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>
                    )}
                  </th>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("benchmark_name")}>
                    Benchmark
                    {sortConfig?.key === "benchmark_name" && (
                      <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>
                    )}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("aum")}>
                    Current value
                    {sortConfig?.key === "aum" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("absolute_return")}>
                    Folio return / XIRR
                    {sortConfig?.key === "absolute_return" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("benchmark_return")}>
                    Benchmark return / XIRR
                    {sortConfig?.key === "benchmark_return" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("benchmark_difference")}>
                    Difference
                    {sortConfig?.key === "benchmark_difference" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 font-semibold">Status</th>
                  <th className="px-4 py-3 font-semibold">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-warm-100/10">
                {sortedRows.map((row) => {
                  const meta = performanceMeta[row.performance];
                  const note = statusNote(row);
                  return (
                    <tr
                      key={row.id}
                      className="align-top transition-colors duration-150 hover:bg-copper-400/[0.035]"
                    >
                      <td className="px-4 py-4">
                        <p className="max-w-[220px] font-medium text-parchment-100 truncate">
                          {row.client_name}
                        </p>
                        <p className="mt-1 font-mono text-[11px] text-parchment-400">
                          {row.folio_number}
                        </p>
                      </td>
                      <td className="max-w-[260px] px-4 py-4">
                        <p className="font-medium text-parchment-200 truncate">
                          {row.scheme_name}
                        </p>
                      </td>
                      <td className="max-w-[220px] px-4 py-4">
                        <p className="font-medium text-parchment-200 truncate">
                          {row.benchmark_name}
                        </p>
                        <p className="mt-1 text-[10px] text-parchment-400">
                          {row.benchmark_status === "reviewed"
                            ? "Review complete"
                            : "Mapping review required"}
                        </p>
                      </td>
                      <td className="px-4 py-4 text-right tabular-nums">
                        {row.aum === null ? (
                          <span className="text-xs italic text-parchment-400">Not available</span>
                        ) : (
                          <span className="font-medium text-parchment-100">{formatCurrency(row.aum)}</span>
                        )}
                      </td>
                      <td className="px-4 py-4 text-right tabular-nums">
                        <p className="font-medium text-parchment-100">{formatPercent(row.absolute_return)}</p>
                        <p className="mt-1 text-[10px] text-parchment-400">XIRR {formatPercent(row.xirr)}</p>
                      </td>
                      <td className="px-4 py-4 text-right tabular-nums">
                        <p className="font-medium text-parchment-100">{formatPercent(row.benchmark_return)}</p>
                        <p className="mt-1 text-[10px] text-parchment-400">{benchmarkReturnLabel(row)}</p>
                      </td>
                      <td className="px-4 py-4 text-right tabular-nums">
                        {row.benchmark_difference === null ? (
                          <span className="text-xs italic text-parchment-400">Not available</span>
                        ) : (
                          <span className={`font-semibold ${getDifferenceClass(row.benchmark_difference)}`}>
                            {formatPercent(row.benchmark_difference)}
                          </span>
                        )}
                      </td>
                      <td className="max-w-[220px] px-4 py-4">
                        <Badge tone={mapTone(meta.tone)}>{meta.label}</Badge>
                        {note && (
                          <Tooltip content={note} position="top">
                            <p className="mt-1.5 text-[10px] leading-4 text-parchment-400 flex items-center gap-1">
                              <span className="h-1.5 w-1.5 rounded-full bg-parchment-400" />
                              View reason
                            </p>
                          </Tooltip>
                        )}
                      </td>
                      <td className="px-4 py-4">
                        <Button
                          variant="secondary"
                          size="xs"
                          onClick={() => setSelectedFolio(row)}
                          aria-label={`View details for ${row.client_name}, folio ${row.folio_number}`}
                          title="Open the shared folio detail popup"
                        >
                          View
                        </Button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
      <FolioDetailDialog
        folio={selectedFolio}
        onClose={() => setSelectedFolio(null)}
      />
    </>
  );
}