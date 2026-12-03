"use client";

import { useMemo, useState } from "react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Tooltip } from "@/components/ui/Tooltip";
import FolioDetailDialog from "@/components/FolioDetailDialog";
import type { FolioRow } from "@/lib/types";

function formatCurrency(value: number | null): string {
  if (value === null) return "Not available";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);
}

function formatUnits(value: number | null): string {
  if (value === null) return "Not available";
  return new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: 3,
  }).format(value);
}

function formatDate(value: string | null): string {
  if (!value) return "Not available";
  return new Date(`${value}T00:00:00`).toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function formatPercent(value: number | null): string {
  if (value === null) return "Not available";
  return `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;
}

function formatDays(value: number | null): string {
  if (value === null) return "Not available";
  return `${value.toLocaleString("en-IN")} days`;
}

function getMatchBadge(status: string) {
  if (status === "matched") return { tone: "success" as const, children: "Matched" };
  if (status === "name_fallback") return { tone: "warning" as const, children: "Name match — review" };
  return { tone: "warning" as const, children: "Unmatched — needs review" };
}

function getBenchmarkBadge(status: string) {
  if (status === "reviewed" || status === "confirmed") return { tone: "info" as const, children: "Reviewed" };
  if (status === "needs_review") return { tone: "warning" as const, children: "Needs Review" };
  return { tone: "warning" as const, children: "Needs mapping" };
}

function getComparisonBadge(status: string) {
  const badges: Record<string, { tone: "success" | "warning" | "danger" | "neutral" | "info"; children: string }> = {
    available: { tone: "info", children: "Compared" },
    mapping_needs_review: { tone: "warning", children: "Mapping needs review" },
    mapping_missing: { tone: "warning", children: "Needs mapping" },
    levels_missing: { tone: "warning", children: "Levels missing" },
    no_transactions: { tone: "neutral", children: "No cash flows" },
    folio_return_unavailable: { tone: "neutral", children: "Folio return unavailable" },
    xirr_unavailable: { tone: "neutral", children: "Benchmark XIRR unavailable" },
  };
  return badges[status] || { tone: "neutral", children: "Not available" };
}

function comparisonMethodLabel(method: FolioRow["benchmark_comparison_method"]): string {
  if (method === "point_to_point") return "Point-to-point absolute return";
  if (method === "cash_flow_xirr") return "Same-dated cash-flow XIRR";
  return "";
}

function getDifferenceClass(diff: number | null): string {
  if (diff === null) return "text-parchment-400";
  if (diff > 0) return "text-emerald-300";
  if (diff < 0) return "text-rose-300";
  return "text-parchment-200";
}

function getDifferenceLabel(diff: number | null): string {
  if (diff === null) return "Not available";
  if (diff > 0) return "Folio ahead of benchmark";
  if (diff < 0) return "Folio behind benchmark";
  return "In line with benchmark";
}

export default function FolioTable({ rows }: { rows: FolioRow[] }) {
  const [selectedFolio, setSelectedFolio] = useState<FolioRow | null>(null);
  const [sortConfig, setSortConfig] = useState<{ key: string; direction: "asc" | "desc" } | null>(null);

  if (rows.length === 0) {
    return (
      <Card>
        <CardContent className="p-10">
          <EmptyState
            icon={
              <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            }
            title="No folios yet"
            description="Upload the four InvestWell files or load the demo data. The folio-level holdings and return table appears after you confirm an import."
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
      const aVal = a[sortConfig.key as keyof FolioRow];
      const bVal = b[sortConfig.key as keyof FolioRow];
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
              <CardTitle className="text-base">Folio-level holdings and returns</CardTitle>
              <CardDescription className="mt-1">
                Gross invested = purchases + SIPs + switch-ins. Net invested = gross invested − redemptions − switch-outs. 
                Folio value is the AUM reported in Folios. Absolute return and XIRR use only dated transaction rows and are never estimated.
              </CardDescription>
            </div>
            <Badge tone="neutral" size="sm">
              {rows.length.toLocaleString("en-IN")} rows
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[3200px] border-collapse text-left text-sm">
              <thead className="border-y border-warm-100/10 bg-ink-800/85 text-[11px] uppercase tracking-[0.14em] text-parchment-400">
                <tr>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("client_name")}>
                    Client
                    {sortConfig?.key === "client_name" && (
                      <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>
                    )}
                  </th>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("folio_number")}>
                    Folio
                    {sortConfig?.key === "folio_number" && (
                      <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>
                    )}
                  </th>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("scheme_name")}>
                    Scheme
                    {sortConfig?.key === "scheme_name" && (
                      <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>
                    )}
                  </th>
                  <th className="px-4 py-3 font-semibold">Type</th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("units")}>
                    Units
                    {sortConfig?.key === "units" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("aum")}>
                    Folio AUM
                    {sortConfig?.key === "aum" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("value_date")}>
                    Valuation date
                    {sortConfig?.key === "value_date" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("gross_invested")}>
                    Total invested (gross)
                    {sortConfig?.key === "gross_invested" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("net_invested")}>
                    Net invested
                    {sortConfig?.key === "net_invested" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("holding_period")}>
                    Holding period
                    {sortConfig?.key === "holding_period" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("absolute_return")}>
                    Folio abs. return
                    {sortConfig?.key === "absolute_return" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("xirr")}>
                    Folio XIRR
                    {sortConfig?.key === "xirr" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 font-semibold">Benchmark / category</th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("benchmark_return")}>
                    Benchmark return / XIRR
                    {sortConfig?.key === "benchmark_return" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 text-right font-semibold cursor-pointer hover:text-parchment-200" onClick={() => handleSort("benchmark_difference")}>
                    Difference
                    {sortConfig?.key === "benchmark_difference" && <span className="ml-1">{sortConfig.direction === "asc" ? "↑" : "↓"}</span>}
                  </th>
                  <th className="px-4 py-3 font-semibold">Client match</th>
                  <th className="px-4 py-3 font-semibold">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-warm-100/10">
                {sortedRows.map((row) => (
                  <tr
                    key={row.id}
                    className="align-top transition-colors duration-150 hover:bg-copper-400/[0.035]"
                  >
                    <td className="px-4 py-4">
                      <p className="max-w-[220px] font-medium text-parchment-100 truncate">
                        {row.client_name}
                      </p>
                      <p className="mt-1 font-mono text-[11px] text-parchment-400">
                        {row.client_iwell_code ?? "No code"}
                      </p>
                    </td>
                    <td className="px-4 py-4 font-mono text-xs text-parchment-400">
                      {row.folio_number}
                    </td>
                    <td className="max-w-[270px] px-4 py-4">
                      <p className="font-medium text-parchment-200 truncate">{row.scheme_name}</p>
                      {row.notes.length > 0 && (
                        <Tooltip content={row.notes.join(" ")} position="top">
                          <p className="mt-1 text-[11px] text-amber-300 flex items-center gap-1">
                            <span className="h-1.5 w-1.5 rounded-full bg-amber-300" />
                            {row.notes.length} note{row.notes.length > 1 ? "s" : ""}
                          </p>
                        </Tooltip>
                      )}
                    </td>
                    <td className="px-4 py-4 text-xs text-parchment-400">{row.folio_type}</td>
                    <td className="px-4 py-4 text-right tabular-nums text-parchment-300">
                      {formatUnits(row.units)}
                    </td>
                    <td className="px-4 py-4 text-right tabular-nums">
                      {row.aum === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <span className="font-medium text-parchment-100">{formatCurrency(row.aum)}</span>
                      )}
                    </td>
                    <td className="px-4 py-4 text-xs text-parchment-400">
                      {formatDate(row.value_date)}
                    </td>
                    <td className="px-4 py-4 text-right tabular-nums">
                      {row.gross_invested === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <>
                          <span className="font-medium text-parchment-100">{formatCurrency(row.gross_invested)}</span>
                          <p className="mt-1 text-[10px] text-parchment-400">
                            {row.transaction_count} transaction{row.transaction_count === 1 ? "" : "s"}
                            {row.missing_date_count > 0 ? ` · ${row.missing_date_count} missing date` : ""}
                            {row.missing_amount_count > 0 ? ` · ${row.missing_amount_count} missing amount` : ""}
                            {row.unknown_transaction_count > 0 ? ` · ${row.unknown_transaction_count} unknown type` : ""}
                          </p>
                        </>
                      )}
                    </td>
                    <td className="px-4 py-4 text-right tabular-nums">
                      {row.net_invested === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <>
                          <span className="font-medium text-parchment-100">{formatCurrency(row.net_invested)}</span>
                          {(row.redemption_proceeds ?? 0) + (row.switch_out_proceeds ?? 0) > 0 && (
                            <p className="mt-1 text-[10px] text-parchment-400">
                              {formatCurrency((row.redemption_proceeds ?? 0) + (row.switch_out_proceeds ?? 0))} redeemed / switched out
                            </p>
                          )}
                        </>
                      )}
                    </td>
                    <td className="px-4 py-4 text-xs">
                      <p className="text-parchment-200">{formatDays(row.holding_period)}</p>
                      {row.first_investment_date && (
                        <p className="mt-1 text-[10px] text-parchment-400">from {formatDate(row.first_investment_date)}</p>
                      )}
                    </td>
                    <td className="px-4 py-4 text-right tabular-nums">
                      {row.absolute_return === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <span className="font-medium text-parchment-100">{formatPercent(row.absolute_return)}</span>
                      )}
                    </td>
                    <td className="px-4 py-4 text-right tabular-nums">
                      {row.xirr === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <span className="font-medium text-parchment-100">{formatPercent(row.xirr)}</span>
                      )}
                    </td>
                    <td className="max-w-[220px] px-4 py-4">
                      <p className="font-medium text-parchment-200 truncate">{row.benchmark_name}</p>
                      <Badge {...getBenchmarkBadge(row.benchmark_status)} size="xs" className="mt-1" />
                      {row.benchmark_comparison_method && (
                        <p className="mt-1 text-[10px] text-parchment-400">{comparisonMethodLabel(row.benchmark_comparison_method)}</p>
                      )}
                    </td>
                    <td className="max-w-[230px] px-4 py-4 text-right tabular-nums">
                      {row.benchmark_return === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <>
                          <span className="font-medium text-parchment-100">{formatPercent(row.benchmark_return)}</span>
                          {row.benchmark_return_type && row.benchmark_return !== null && (
                            <p className="mt-1 text-[10px] text-parchment-400">
                              {row.benchmark_return_type === "absolute" ? "absolute return" : "XIRR"}
                            </p>
                          )}
                          <div className="mt-1 flex justify-end">
                            <Badge {...getComparisonBadge(row.benchmark_comparison_status)} size="xs" />
                          </div>
                          {row.benchmark_comparison_note && (
                            <Tooltip content={row.benchmark_comparison_note} position="top">
                              <p className="mt-1 text-[10px] text-parchment-400 flex items-center gap-1">
                                <span className="h-1.5 w-1.5 rounded-full bg-parchment-400" />
                                View note
                              </p>
                            </Tooltip>
                          )}
                        </>
                      )}
                    </td>
                    <td className="px-4 py-4 text-right tabular-nums">
                      {row.benchmark_difference === null ? (
                        <span className="text-xs italic text-parchment-400">Not available</span>
                      ) : (
                        <>
                          <span className={`font-semibold ${getDifferenceClass(row.benchmark_difference)}`}>
                            {formatPercent(row.benchmark_difference)}
                          </span>
                          <p className={`mt-1 text-[10px] ${getDifferenceClass(row.benchmark_difference)}`}>
                            {getDifferenceLabel(row.benchmark_difference)}
                          </p>
                        </>
                      )}
                    </td>
                    <td className="px-4 py-4">
                      <Badge {...getMatchBadge(row.match_status)} size="xs" />
                      {row.match_note && (
                        <Tooltip content={row.match_note} position="top">
                          <p className="mt-1 max-w-[220px] text-[11px] text-parchment-400 flex items-center gap-1">
                            <span className="h-1.5 w-1.5 rounded-full bg-parchment-400" />
                            View note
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
                ))}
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