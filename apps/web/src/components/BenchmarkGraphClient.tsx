"use client";

import Link from "next/link";
import {
  useCallback,
  useDeferredValue,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Skeleton, SkeletonCard } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorState } from "@/components/ui/ErrorState";
import { Tooltip } from "@/components/ui/Tooltip";
import AppNav from "@/components/AppNav";
import BenchmarkGraph, {
  type BenchmarkGraphHandle,
} from "@/components/BenchmarkGraph";
import BenchmarkGraphInspector from "@/components/BenchmarkGraphInspector";
import FolioDetailDialog from "@/components/FolioDetailDialog";
import { api } from "@/lib/api";
import { formatDate } from "@/lib/format";
import { fullscreenWorkspaceClass, nextFullscreenState } from "@/lib/fullscreen";
import { buildGraphLayout } from "@/lib/graphLayout";
import type {
  BenchmarkGraphCluster,
  BenchmarkGraphFolio,
  BenchmarkGraphResponse,
  BenchmarkGraphReconciliation,
  FolioPrimaryStatus,
} from "@/lib/types";

type PerformanceFilter =
  | "all"
  | "ahead"
  | "behind"
  | "in_line"
  | "data_not_available"
  | "no_valuation"
  | "insufficient_history"
  | "unmapped";

const FILTER_OPTIONS: Array<{ value: PerformanceFilter; label: string; tone: "success" | "warning" | "danger" | "neutral" | "info" }> = [
  { value: "all", label: "All", tone: "neutral" },
  { value: "ahead", label: "Ahead", tone: "success" },
  { value: "behind", label: "Behind", tone: "danger" },
  { value: "in_line", label: "In line", tone: "warning" },
  { value: "data_not_available", label: "Data Not Available", tone: "neutral" },
  { value: "no_valuation", label: "No Valuation", tone: "warning" },
  { value: "insufficient_history", label: "Insufficient History", tone: "warning" },
  { value: "unmapped", label: "Unmapped", tone: "danger" },
];

function MetricCard({
  label,
  value,
  note,
  tone = "text-darkgrey-900",
  onClick,
  active = false,
  badge,
}: {
  label: string;
  value: string | number;
  note?: string;
  tone?: string;
  onClick?: () => void;
  active?: boolean;
  badge?: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`card-default relative overflow-hidden p-4 transition-colors ${
        onClick
          ? "cursor-pointer hover:border-purple-pastel-300 hover:bg-purple-pastel-50"
          : ""
      } ${active ? "ring-2 ring-purple-pastel-400/50" : ""}`}
      aria-pressed={active}
    >
      <span
        aria-hidden
        className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-purple-pastel-400/45 via-purple-pastel-100 to-transparent"
      />
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="eyebrow">{label}</p>
          <p className={`mt-1.5 text-2xl font-semibold tracking-tight ${tone}`}>
            {typeof value === "number" ? value.toLocaleString("en-IN") : value}
          </p>
          {note && <p className="mt-0.5 text-[10px] text-darkgrey-500">{note}</p>}
        </div>
        {badge && <div className="flex-shrink-0 mt-1">{badge}</div>}
      </div>
    </button>
  );
}

function LegendDot({ className, label }: { className: string; label: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 text-[11px] text-darkgrey-500">
      <span className={`h-2.5 w-2.5 rounded-full ${className}`} />
      {label}
    </span>
  );
}

function performanceFilterLabel(filter: PerformanceFilter): string {
  const option = FILTER_OPTIONS.find((o) => o.value === filter);
  return option?.label || "All";
}

function performanceFilterTone(filter: PerformanceFilter): "success" | "warning" | "danger" | "neutral" | "info" {
  const option = FILTER_OPTIONS.find((o) => o.value === filter);
  return option?.tone || "neutral";
}

function clientKey(folio: BenchmarkGraphFolio): string {
  return folio.client_id === null ? "unmatched" : String(folio.client_id);
}

export default function BenchmarkGraphClient() {
  const [data, setData] = useState<BenchmarkGraphResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const deferredQuery = useDeferredValue(query);
  const [performanceFilter, setPerformanceFilter] =
    useState<PerformanceFilter>("all");
  const [selectedClusterId, setSelectedClusterId] = useState<string | null>(
    null,
  );
  const [selectedFolioId, setSelectedFolioId] = useState<string | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const graphRef = useRef<BenchmarkGraphHandle | null>(null);
  const workspaceRef = useRef<HTMLDivElement | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const timeoutPromise = new Promise((_, reject) =>
        setTimeout(() => reject(new Error("Request timed out")), 10000)
      );
      const payload = await Promise.race([
        api.benchmarkGraph(),
        timeoutPromise,
      ]) as Awaited<ReturnType<typeof api.benchmarkGraph>>;
      setData(payload);
      setError(null);
    } catch (err) {
      if (err instanceof Error && err.message === "Request timed out") {
        setError("Request timed out. Make sure the local API is running at " + api.baseUrl + ".");
      } else {
        setError(
          err instanceof Error
            ? `${err.message}. Make sure the local API is running at ${api.baseUrl}.`
            : "Could not load the benchmark graph.",
        );
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    function handleFullscreenChange() {
      setIsFullscreen(document.fullscreenElement === workspaceRef.current);
    }
    document.addEventListener("fullscreenchange", handleFullscreenChange);
    return () =>
      document.removeEventListener("fullscreenchange", handleFullscreenChange);
  }, []);

  useEffect(() => {
    if (!isFullscreen) return;
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key !== "Escape") return;
      if (document.fullscreenElement) {
        void document.exitFullscreen().catch(() => undefined);
      }
      setIsFullscreen(false);
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isFullscreen]);

  const toggleFullscreen = useCallback(async () => {
    const target = workspaceRef.current;
    const next = nextFullscreenState(isFullscreen, "toggle");
    setIsFullscreen(next);
    if (!target) return;
    try {
      if (next) {
        if (target.requestFullscreen) await target.requestFullscreen();
      } else if (document.fullscreenElement) {
        await document.exitFullscreen();
      }
    } catch {
      // The fixed workspace class is the fallback when the browser refuses
      // or does not support the Fullscreen API.
    }
  }, [isFullscreen]);

  const clusters = useMemo<BenchmarkGraphCluster[]>(
    () => data?.clusters ?? [],
    [data],
  );
  const layout = useMemo(() => buildGraphLayout(clusters), [clusters]);
  const allFolios = useMemo(
    () => clusters.flatMap((cluster) => cluster.folios),
    [clusters],
  );
  const folioById = useMemo(() => {
    const result = new Map<string, BenchmarkGraphFolio>();
    for (const folio of allFolios) result.set(folio.id, folio);
    return result;
  }, [allFolios]);

  const visibleClusterIds = useMemo(() => {
    return new Set(clusters.map((cluster) => cluster.id));
  }, [clusters]);

  const visibleFolioIds = useMemo(() => {
    const visible = new Set<string>();
    for (const cluster of clusters) {
      if (!visibleClusterIds.has(cluster.id)) continue;
      for (const folio of cluster.folios) {
        if (
          performanceFilter !== "all" &&
          folio.performance !== performanceFilter
        ) {
          continue;
        }
        visible.add(folio.id);
      }
    }
    return visible;
  }, [clusters, performanceFilter, visibleClusterIds]);

  const search = deferredQuery.trim().toLowerCase();
  const searchActive = search.length > 0;

  const matchedFolioIds = useMemo(() => {
    const matched = new Set<string>();
    if (!searchActive) return matched;
    for (const cluster of clusters) {
      if (!visibleClusterIds.has(cluster.id)) continue;
      const clusterMatches = cluster.name.toLowerCase().includes(search);
      for (const folio of cluster.folios) {
        if (!visibleFolioIds.has(folio.id)) continue;
        if (
          clusterMatches ||
          folio.client_name.toLowerCase().includes(search) ||
          folio.folio_number.toLowerCase().includes(search) ||
          folio.scheme_name.toLowerCase().includes(search) ||
          folio.benchmark_name.toLowerCase().includes(search)
        ) {
          matched.add(folio.id);
        }
      }
    }
    return matched;
  }, [clusters, search, searchActive, visibleClusterIds, visibleFolioIds]);

  const matchedClusterIds = useMemo(() => {
    const matched = new Set<string>();
    if (!searchActive) return matched;
    for (const cluster of clusters) {
      if (!visibleClusterIds.has(cluster.id)) continue;
      const clusterMatches = cluster.name.toLowerCase().includes(search);
      const folioMatches = cluster.folios.some(
        (folio) => visibleFolioIds.has(folio.id) && matchedFolioIds.has(folio.id),
      );
      if (clusterMatches || folioMatches) matched.add(cluster.id);
    }
    return matched;
  }, [
    clusters,
    matchedFolioIds,
    search,
    searchActive,
    visibleClusterIds,
    visibleFolioIds,
  ]);

  const matchCount = matchedFolioIds.size + matchedClusterIds.size;

  const selectedCluster = useMemo(
    () =>
      clusters.find((cluster) => cluster.id === selectedClusterId) ?? null,
    [clusters, selectedClusterId],
  );
  const selectedFolio = selectedFolioId
    ? folioById.get(selectedFolioId) ?? null
    : null;

  useEffect(() => {
    if (selectedClusterId && !visibleClusterIds.has(selectedClusterId)) {
      setSelectedClusterId(null);
    }
  }, [selectedClusterId, visibleClusterIds]);

  const visibleFolioCount = visibleFolioIds.size;
  const hasData = data?.meta.has_data ?? false;

  function clearFilters() {
    setPerformanceFilter("all");
    setQuery("");
  }

  const showEmptyGraph =
    !loading && data !== null && visibleClusterIds.size === 0;

  // Graph Skeleton for loading state
  const GraphSkeleton = () => (
    <main className="mx-auto w-full max-w-[1700px] px-4 py-6 sm:px-6 lg:px-8 space-y-5 animate-fade-in">
      <header className="mb-6">
        <Skeleton variant="rectangular" width="200" height="24" className="mb-3" />
        <Skeleton variant="rectangular" width="350" height="32" className="mb-2" />
        <Skeleton variant="text" lines={2} />
      </header>
      <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 xl:grid-cols-8">
        {Array.from({ length: 8 }).map((_, i) => (
          <SkeletonCard key={i} lines={2} />
        ))}
      </div>
      <SkeletonCard lines={2} />
      <div className="panel p-4">
        <Skeleton variant="rectangular" width="100%" height="600" className="rounded-xl" />
      </div>
    </main>
  );

  if (loading && !data) {
    return <GraphSkeleton />;
  }

  return (
    <main className="mx-auto w-full max-w-[1700px] px-4 py-6 sm:px-6 lg:px-8">
      <header className="mb-6 animate-slide-up">
        <div className="mb-3">
          <AppNav active="graph" />
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl font-semibold tracking-tight text-darkgrey-900 sm:text-3xl">
            Benchmark Cluster Graph
          </h1>
          <Badge tone="info" size="sm">
            Local only
          </Badge>
          {data?.meta.valuation_date && (
            <Badge tone="neutral" size="sm">
              Valuation {formatDate(data.meta.valuation_date)}
            </Badge>
          )}
        </div>
        <p className="mt-2 max-w-3xl text-sm leading-5 text-darkgrey-500">
          A clustered view of every locally mapped benchmark and its folios.
          Client names stay primary, scheme names appear as you zoom, and node
          colours use the existing benchmark comparison results.
        </p>
      </header>

      {error && (
        <ErrorState
          message={error}
          className="mb-4 animate-slide-up"
        />
      )}

      {!hasData && !loading && (
        <div className="mb-4 animate-slide-up">
          <EmptyState
            icon={
              <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            }
            title="No snapshot loaded"
            description="No folio snapshot is loaded. The benchmark nuclei still appear with zero folios so empty categories remain visible."
            action={{
              label: "Open Upload",
              onClick: () => window.location.href = "/",
              variant: "secondary",
            }}
          />
        </div>
      )}

      <div className="animate-fade-in">
        <div className="mb-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3 xl:grid-cols-8">
          {FILTER_OPTIONS.map((option) => (
            <MetricCard
              key={option.value}
              label={option.label}
              value={data?.summary[option.value === "all" ? "benchmarks" : option.value] ?? 0}
              note={
                option.value === "all"
                  ? "Nuclei in the graph"
                  : option.value === "ahead"
                    ? "Green nodes"
                    : option.value === "behind"
                      ? "Red nodes"
                      : option.value === "in_line"
                        ? "Yellow nodes"
                        : option.value === "data_not_available"
                          ? "Missing TRI data"
                          : option.value === "no_valuation"
                            ? "No client PortfolioValuation"
                            : option.value === "insufficient_history"
                              ? "No transaction history"
                              : "No benchmark mapping"
              }
              tone={
                option.value === "ahead"
                  ? "text-emerald-300"
                  : option.value === "behind"
                    ? "text-rose-300"
                    : option.value === "in_line"
                      ? "text-amber-300"
                      : option.value === "data_not_available"
                        ? "text-parchment-300"
                        : option.value === "no_valuation"
                          ? "text-amber-300"
                          : option.value === "insufficient_history"
                            ? "text-amber-300"
                            : option.value === "unmapped"
                              ? "text-rose-300"
                              : "text-darkgrey-900"
              }
              onClick={() =>
                setPerformanceFilter(
                  performanceFilter === option.value ? "all" : option.value,
                )
              }
              active={performanceFilter === option.value}
              badge={
                performanceFilter === option.value ? (
                  <Badge tone={option.tone} size="xs">Active</Badge>
                ) : null
              }
            />
          ))}
        </div>

        <Card className="mb-4">
          <CardContent className="p-4 pt-0">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
              <label className="block min-w-0 flex-1">
                <span className="eyebrow">Search the graph</span>
                <div className="relative mt-1.5">
                  <input
                    aria-label="Search client, folio, scheme or benchmark"
                    className="input-field pr-10"
                    onChange={(event) => setQuery(event.target.value)}
                    placeholder="Search client, folio, scheme or benchmark…"
                    type="search"
                    value={query}
                  />
                  {searchActive && (
                    <button
                      type="button"
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-darkgrey-500 hover:text-parchment-200"
                      onClick={() => setQuery("")}
                    >
                      <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  )}
                </div>
              </label>
              <label className="block min-w-[220px]">
                <span className="eyebrow">Performance Filter</span>
                <select
                  aria-label="Filter by performance sector"
                  className="input-field mt-1.5 w-full"
                  onChange={(event) =>
                    setPerformanceFilter(
                      event.target.value as PerformanceFilter,
                    )
                  }
                  value={performanceFilter}
                >
                  {FILTER_OPTIONS.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="flex flex-wrap items-center gap-2 border-t border-warm-100/10 pt-3 text-xs text-darkgrey-500">
              <span>
                Showing{" "}
                <strong className="font-medium text-parchment-200">
                  {visibleFolioCount.toLocaleString("en-IN")}
                </strong>{" "}
                of{" "}
                <strong className="font-medium text-parchment-200">
                  {(data?.summary.folios ?? 0).toLocaleString("en-IN")}
                </strong>{" "}
                folios
              </span>
              {searchActive && (
                <>
                  <span className="text-darkgrey-9000">·</span>
                  <span>
                    {matchCount > 0
                      ? `${matchCount} matching node${matchCount === 1 ? "" : "s"} highlighted`
                      : "No matching nodes"}
                  </span>
                </>
              )}
              <span className="text-darkgrey-9000">·</span>
              <Tooltip content="Zoom to the matching nodes" position="top">
                <button
                  className="font-medium text-steelblue-600 hover:text-steelblue-700 disabled:cursor-not-allowed disabled:text-darkgrey-9000 disabled:hover:text-darkgrey-9000"
                  disabled={!searchActive || matchCount === 0}
                  onClick={() => graphRef.current?.focusMatches()}
                  type="button"
                >
                  Focus matches
                </button>
              </Tooltip>
              <Tooltip content="Fit all clusters to screen" position="top">
                <button
                  className="font-medium text-steelblue-600 hover:text-steelblue-700"
                  onClick={() => graphRef.current?.fitToScreen()}
                  type="button"
                >
                  Fit to screen
                </button>
              </Tooltip>
              <Tooltip content="Reset view and clear selection" position="top">
                <button
                  className="font-medium text-steelblue-600 hover:text-steelblue-700"
                  onClick={() => graphRef.current?.resetView()}
                  type="button"
                >
                  Reset view
                </button>
              </Tooltip>
              <Tooltip content={isFullscreen ? "Exit fullscreen and return to the page" : "Show the graph, search and filters in fullscreen"} position="top">
                <button
                  aria-pressed={isFullscreen}
                  className="font-semibold text-steelblue-600 hover:text-steelblue-700"
                  onClick={() => void toggleFullscreen()}
                  type="button"
                >
                  {isFullscreen ? "Exit fullscreen" : "Fullscreen"}
                </button>
              </Tooltip>
              <Tooltip content={performanceFilter !== "all" ? "Reset performance sector filter" : "No filters are active"} position="top">
                <button
                  className="font-medium text-steelblue-600 hover:text-steelblue-700 disabled:cursor-not-allowed disabled:text-darkgrey-9000 disabled:hover:text-darkgrey-9000"
                  disabled={performanceFilter === "all"}
                  onClick={clearFilters}
                  type="button"
                >
                  Clear filters
                </button>
              </Tooltip>
              {performanceFilter !== "all" && (
                <Badge tone={performanceFilterTone(performanceFilter)} size="xs">
                  Filter: {performanceFilterLabel(performanceFilter)}
                </Badge>
              )}
            </div>
          </CardContent>
        </Card>

        <div
          className={fullscreenWorkspaceClass(isFullscreen)}
          data-graph-fullscreen={isFullscreen ? "true" : "false"}
          ref={workspaceRef}
        >
          {isFullscreen && (
            <Card className="mb-3">
              <CardContent className="p-3 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-darkgrey-900">
                    Benchmark Cluster Graph
                  </p>
                  <p className="text-[11px] text-darkgrey-500">
                    Fullscreen view · press Esc or use Exit fullscreen to return.
                  </p>
                </div>
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => void toggleFullscreen()}
                  type="button"
                >
                  Exit fullscreen
                </Button>
              </CardContent>
            </Card>
          )}
          <section className="panel mb-4 p-4">
            {showEmptyGraph ? (
              <EmptyState
                icon={
                  <svg className="h-8 w-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0z" />
                  </svg>
                }
                title="No benchmarks match this filter"
                description="Clear the performance sector filter to bring every cluster back into view."
                action={{
                  label: "Clear filters",
                  onClick: clearFilters,
                  variant: "secondary",
                }}
              />
            ) : (
              <BenchmarkGraph
                clusters={clusters}
                filterKey={performanceFilter}
                fullscreen={isFullscreen}
                layout={layout}
                matchCount={matchCount}
                matchedClusterIds={matchedClusterIds}
                matchedFolioIds={matchedFolioIds}
                onClearSelection={() => {
                  setSelectedClusterId(null);
                  setSelectedFolioId(null);
                }}
                onSelectCluster={(clusterId) => {
                  setSelectedClusterId(clusterId);
                  setSelectedFolioId(null);
                }}
                onSelectFolio={(folioId) => {
                  setSelectedFolioId(folioId);
                }}
                onToggleFullscreen={() => void toggleFullscreen()}
                ref={graphRef}
                searchActive={searchActive}
                searchKey={`${search}|${performanceFilter}|${matchCount}`}
                selectedClusterId={selectedClusterId}
                selectedFolioId={selectedFolioId}
                visibleClusterIds={visibleClusterIds}
                visibleFolioIds={visibleFolioIds}
              />
            )}
            <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1.5 px-1">
              <LegendDot
                className="bg-darkgrey-900 ring-2 ring-purple-pastel-400/50"
                label="Benchmark nucleus"
              />
              <LegendDot className="bg-emerald-400" label="Ahead" />
              <LegendDot className="bg-rose-400" label="Behind" />
              <LegendDot className="bg-[#c8b59e]" label="In line" />
              <LegendDot className="bg-parchment-400" label="Data Not Available" />
              <LegendDot className="bg-amber-400" label="No Valuation / Insufficient History" />
              <LegendDot className="bg-rose-400" label="Unmapped" />
              <span className="ml-auto text-[10px] text-darkgrey-9000">
                {layout.folios.length > 0
                  ? "Client names at standard zoom · scheme names when closer · hover for full detail."
                  : "No folio nodes to label."}
              </span>
            </div>
          </section>

          <div
            className={
              isFullscreen
                ? "grid gap-4"
                : "grid gap-4 xl:grid-cols-[minmax(0,1fr)_390px]"
            }
          >
            <div className="min-w-0">
              {!isFullscreen && (
                <BenchmarkGraphInspector
                  cluster={selectedCluster}
                  onFocusCluster={(clusterId) =>
                    graphRef.current?.focusCluster(clusterId)
                  }
                  onSelectFolio={(folioId) => setSelectedFolioId(folioId)}
                />
              )}
            </div>
          </div>
        </div>

        <FolioDetailDialog
          folio={selectedFolio}
          onClose={() => setSelectedFolioId(null)}
        />

        {data?.reconciliation && (
          <Card className="mt-6" aria-labelledby="reconciliation-heading">
            <CardHeader>
              <CardTitle className="text-sm font-semibold text-darkgrey-900">
                Folio Coverage Reconciliation
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4 text-sm">
                <MetricCard
                  label="Total Folios"
                  value={data.reconciliation.total_folios.toLocaleString("en-IN")}
                />
                <MetricCard
                  label="In Benchmark Clusters"
                  value={data.reconciliation.folios_in_benchmark_clusters.toLocaleString("en-IN")}
                  tone="text-emerald-300"
                />
                <MetricCard
                  label="Unmapped"
                  value={data.reconciliation.folios_unmapped.toLocaleString("en-IN")}
                  tone="text-rose-300"
                />
                <MetricCard
                  label="No Valuation"
                  value={data.reconciliation.folios_no_valuation.toLocaleString("en-IN")}
                  tone="text-amber-300"
                />
                <MetricCard
                  label="Insufficient History"
                  value={data.reconciliation.folios_insufficient_history.toLocaleString("en-IN")}
                  tone="text-amber-300"
                />
                <MetricCard
                  label="Data Not Available"
                  value={data.reconciliation.folios_data_not_available.toLocaleString("en-IN")}
                  tone="text-parchment-300"
                />
                <MetricCard
                  label="Ahead"
                  value={data.reconciliation.folios_ahead.toLocaleString("en-IN")}
                  tone="text-emerald-300"
                />
                <MetricCard
                  label="Behind"
                  value={data.reconciliation.folios_behind.toLocaleString("en-IN")}
                  tone="text-rose-300"
                />
                <MetricCard
                  label="In Line"
                  value={data.reconciliation.folios_in_line.toLocaleString("en-IN")}
                  tone="text-amber-300"
                />
                <MetricCard
                  label="Reconciliation"
                  value={data.reconciliation.reconciles ? "✓ Balanced" : "✗ Mismatch"}
                  tone={data.reconciliation.reconciles ? "text-emerald-300" : "text-rose-300"}
                />
              </div>
              <p className="mt-3 text-xs text-darkgrey-500">
                Total folios = In Benchmark Clusters + Unmapped + No Valuation + Insufficient History. 
                Data Not Available folios remain in their benchmark clusters.
                {data.reconciliation.reconciles ? "" : " ⚠️ Counts do not reconcile - investigate."}
              </p>
            </CardContent>
          </Card>
        )}

        <footer className="mt-6 flex flex-col gap-2 border-t border-warm-100/15 pt-4 text-xs text-darkgrey-500 sm:flex-row sm:items-center sm:justify-between">
          <p>
            Graph nodes are grouped from reviewed benchmark mappings and
            existing folio comparison results. Missing mappings, levels or folio
            AUM are shown as review or unavailable states, never repaired.
          </p>
          <p>
            Benchmark data:{" "}
            <span className="text-parchment-300">
              {data?.meta.benchmark_data ?? "Not available"}
            </span>
          </p>
        </footer>
      </div>
    </main>
  );
}