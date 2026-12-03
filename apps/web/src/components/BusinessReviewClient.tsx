"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { SearchableSelect } from "@/components/SearchableSelect";
import { Skeleton, SkeletonCard } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorState } from "@/components/ui/ErrorState";
import AppNav from "@/components/AppNav";
import BusinessConcentration from "@/components/BusinessConcentration";
import BusinessReviewTable from "@/components/BusinessReviewTable";
import DataQualityReview from "@/components/DataQualityReview";
import ReviewStatusPanel from "@/components/ReviewStatusPanel";
import { api } from "@/lib/api";
import { formatCurrency, formatDate } from "@/lib/format";
import type { BusinessReviewResponse } from "@/lib/types";

const sortLabels: Record<string, string> = {
  current_value: "current value",
  difference: "difference",
  xirr: "XIRR",
  client_name: "client name",
};

function SummaryCard({
  label,
  value,
  note,
  tone = "text-parchment-50",
}: {
  label: string;
  value: string | number;
  note: string;
  tone?: string;
}) {
  return (
    <Card className="p-4">
      <p className="eyebrow">{label}</p>
      <p className={`mt-1.5 text-2xl font-semibold tracking-tight ${tone}`}>
        {typeof value === "number" ? value.toLocaleString("en-IN") : value}
      </p>
      <p className="mt-0.5 text-[10px] leading-4 text-parchment-400">{note}</p>
    </Card>
  );
}

export default function BusinessReviewClient() {
  const [data, setData] = useState<BusinessReviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [performance, setPerformance] = useState("behind");
  const [benchmark, setBenchmark] = useState("all");
  const [client, setClient] = useState("all");
  const [minimumInput, setMinimumInput] = useState("");
  const [minimum, setMinimum] = useState<number | null>(null);
  const [sort, setSort] = useState("current_value");
  const [direction, setDirection] = useState("desc");
  const requestId = useRef(0);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      const trimmed = minimumInput.trim();
      if (!trimmed) {
        setMinimum(null);
        return;
      }
      const parsed = Number(trimmed);
      setMinimum(
        Number.isFinite(parsed) && parsed >= 0 ? parsed : null,
      );
    }, 350);
    return () => window.clearTimeout(timer);
  }, [minimumInput]);

  const refresh = useCallback(async () => {
    const currentRequest = requestId.current + 1;
    requestId.current = currentRequest;
    setLoading(true);
    try {
      const payload = await api.businessReview({
        performance,
        benchmark,
        client,
        minCurrentValue: minimum,
        sort,
        direction,
      });
      if (requestId.current === currentRequest) {
        setData(payload);
        setError(null);
      }
    } catch (err) {
      if (requestId.current === currentRequest) {
        setError(
          err instanceof Error
            ? `${err.message}. Make sure the local API is running at ${api.baseUrl}.`
            : "Could not load the Business Review.",
        );
      }
    } finally {
      if (requestId.current === currentRequest) setLoading(false);
    }
  }, [benchmark, client, direction, minimum, performance, sort]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  function clearFilters() {
    setPerformance("all");
    setBenchmark("all");
    setClient("all");
    setMinimumInput("");
    setMinimum(null);
    setSort("current_value");
    setDirection("desc");
  }

  const hasData = data?.meta.has_data ?? false;
  const summary = data?.summary;
  const attention = data?.attention;
  const filtersCleared =
    performance === "all" &&
    benchmark === "all" &&
    client === "all" &&
    minimumInput.trim() === "" &&
    sort === "current_value" &&
    direction === "desc";
  const filterLine = attention
    ? `${attention.matching.toLocaleString("en-IN")} of ${attention.total_folios.toLocaleString("en-IN")} folios shown · sorted by ${sortLabels[sort]} (${direction === "desc" ? "descending" : "ascending"})`
    : "";

  // Skeleton for loading state
  const ReviewSkeleton = () => (
    <main className="mx-auto w-full max-w-[1700px] px-4 py-6 sm:px-6 lg:px-8 space-y-5 animate-fade-in">
      <header className="mb-6">
        <Skeleton variant="rectangular" width="200" height="24" className="mb-3" />
        <Skeleton variant="rectangular" width="400" height="32" className="mb-2" />
        <Skeleton variant="text" lines={2} />
      </header>
      <div className="grid grid-cols-2 gap-2.5 md:grid-cols-3 xl:grid-cols-6">
        {Array.from({ length: 6 }).map((_, i) => (
          <SkeletonCard key={i} lines={2} />
        ))}
      </div>
      <SkeletonCard lines={3} />
      <SkeletonCard lines={3} />
    </main>
  );

  return (
    <main className="mx-auto w-full max-w-[1700px] px-4 py-6 sm:px-6 lg:px-8">
      <header className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <div className="mb-3">
            <AppNav active="review" />
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl font-semibold tracking-tight text-parchment-50 sm:text-3xl">
              Business Review
            </h1>
            <Badge tone="info" size="sm">
              Local only
            </Badge>
            <Badge tone="neutral" size="sm">
              Actionable review
            </Badge>
          </div>
          <p className="mt-2 max-w-3xl text-sm leading-5 text-parchment-400">
            A practical review of underperformers, data gaps, business
            concentration and review readiness. Everything is grouped from the
            existing local snapshot, folio calculations and benchmark comparison
            results; no new calculation or external fetch is added.
          </p>
        </div>
        <Card className="p-3 text-xs text-parchment-400" variant="muted">
          <p className="font-medium text-parchment-200">Milestone 5.1</p>
          <p className="mt-1">
            Underperformers · data quality · concentration · coverage
          </p>
          <p className="mt-1">
            Green = ahead · red = behind · amber = review · grey = unavailable
          </p>
          {data?.meta.valuation_date && (
            <p className="mt-1 text-parchment-400">
              Valuation date: {formatDate(data.meta.valuation_date)}
            </p>
          )}
        </Card>
      </header>

      {error && (
        <ErrorState
          message={error}
          className="mb-4 animate-slide-up"
        />
      )}

      {!hasData && !loading ? (
        <section className="panel flex flex-col items-center px-6 py-14 text-center animate-fade-in">
          <EmptyState
            icon={
              <svg className="h-8 w-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            }
            title="No snapshot to review yet"
            description="Load the demo data or import the four InvestWell files on the Dashboard. The Business Review appears after a snapshot is confirmed."
            action={{
              label: "Open Dashboard",
              onClick: () => window.location.href = "/",
              variant: "primary",
            }}
          />
        </section>
      ) : loading && !data ? (
        <ReviewSkeleton />
      ) : data && summary && attention ? (
        <div className="space-y-5 animate-fade-in">
          <div className="grid grid-cols-2 gap-2.5 md:grid-cols-3 xl:grid-cols-6">
            <SummaryCard
              label="Underperforming"
              note={
                summary.underperforming_value === null
                  ? "Folios behind their benchmark"
                  : `${formatCurrency(summary.underperforming_value)} current value in review`
              }
              tone="text-rose-300"
              value={summary.behind}
            />
            <SummaryCard
              label="Ahead"
              note="Folios ahead of benchmark"
              tone="text-emerald-300"
              value={summary.ahead}
            />
            <SummaryCard
              label="Needs review"
              note="Mapping or comparison review"
              tone="text-amber-300"
              value={summary.needs_review}
            />
            <SummaryCard
              label="Not available"
              note="No usable comparison"
              tone="text-parchment-300"
              value={summary.not_available}
            />
            <SummaryCard
              label="Data review"
              note={`${summary.data_quality_groups} group${summary.data_quality_groups === 1 ? "" : "s"} with items`}
              tone="text-amber-300"
              value={summary.data_quality_items}
            />
            <SummaryCard
              label="Comparable"
              note={`${summary.comparison_coverage.toFixed(1)}% coverage`}
              tone="text-copper-300"
              value={`${summary.comparisons_available} / ${summary.folios}`}
            />
          </div>

          <section className="panel p-4">
            <Card>
              <CardHeader className="px-0 pb-0">
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
                  <label className="block">
                    <span className="eyebrow">Performance</span>
                    <SearchableSelect
                      options={["all", "ahead", "behind", "in_line", "not_available", "needs_review"]}
                      value={performance}
                      onChange={setPerformance}
                      placeholder="All statuses"
                    />
                  </label>

                  <label className="block">
                    <span className="eyebrow">Benchmark / category</span>
                    <SearchableSelect
                      options={["all", ...attention.filter_options.benchmarks.map((item) => item.name)]}
                      value={benchmark}
                      onChange={setBenchmark}
                      placeholder="All benchmarks"
                    />
                  </label>

                  <label className="block">
                    <span className="eyebrow">Client</span>
                    <SearchableSelect
                      options={["all", ...attention.filter_options.clients.map((item) => item.key)]}
                      value={client}
                      onChange={setClient}
                      placeholder="All clients"
                    />
                  </label>

                  <label className="block">
                    <span className="eyebrow">Minimum current value</span>
                    <div className="relative mt-1.5">
                      <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-sm text-parchment-400">
                        ₹
                      </span>
                      <Input
                        type="number"
                        placeholder="Any value"
                        step="10000"
                        min="0"
                        value={minimumInput}
                        onChange={(event) => setMinimumInput(event.target.value)}
                      />
                    </div>
                  </label>

                  <label className="block">
                    <span className="eyebrow">Sort by</span>
                    <SearchableSelect
                      options={["current_value", "difference", "xirr", "client_name"]}
                      value={sort}
                      onChange={setSort}
                      placeholder="Current value"
                    />
                  </label>

                  <label className="block">
                    <span className="eyebrow">Order</span>
                    <SearchableSelect
                      options={["desc", "asc"]}
                      value={direction}
                      onChange={setDirection}
                      placeholder="Descending"
                    />
                  </label>
                </div>
              </CardHeader>

              <CardContent className="px-0 pt-3">
                <div className="mt-3 flex flex-wrap items-center gap-x-3 gap-y-2 border-t border-warm-100/10 pt-3 text-xs text-parchment-400">
                  <span>{filterLine}</span>
                  {loading && <span className="text-copper-300">Updating…</span>}
                  <span className="text-parchment-600">·</span>
                  <Button
                    variant="ghost"
                    size="xs"
                    disabled={performance === "behind"}
                    onClick={() => setPerformance("behind")}
                    title={
                      performance === "behind"
                        ? "Only underperforming folios are already shown"
                        : "Show only folios behind their benchmark"
                    }
                    type="button"
                  >
                    Show only underperformers
                  </Button>
                  <Button
                    variant="ghost"
                    size="xs"
                    disabled={filtersCleared}
                    onClick={clearFilters}
                    title={
                      filtersCleared
                        ? "Filters are already cleared to all statuses"
                        : "Reset every filter and sort control"
                    }
                    type="button"
                  >
                    Clear filters
                  </Button>
                  {(!filtersCleared) && (
                    <Badge tone="info" size="xs">
                      Filters active
                    </Badge>
                  )}
                </div>
              </CardContent>
            </Card>
          </section>

          <section className="panel overflow-hidden">
            <Card className="p-4">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <CardTitle className="text-base">Folios needing attention</CardTitle>
                    <Badge tone="neutral" size="sm">
                      {attention.matching.toLocaleString("en-IN")} shown
                    </Badge>
                  </div>
                  <CardDescription className="mt-1 max-w-3xl">
                    The default view lists underperforming folios with the largest
                    current value first. Use the filters to focus on a benchmark,
                    client, performance state or material holding size.
                  </CardDescription>
                </div>
                <Button variant="secondary" size="xs" onClick={() => window.location.href = "/graph"}>
                  Open graph
                </Button>
                <BusinessReviewTable
                  onClearFilters={clearFilters}
                  rows={attention.folios}
                />
              </div>
            </Card>
            </section>

            <DataQualityReview data={data.data_quality} />
            <BusinessConcentration data={data.concentration} />
            <ReviewStatusPanel data={data.review_status} />
          </div>
        ) : null}
      </main>
    );
  }