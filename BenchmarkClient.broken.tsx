"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import AppNav from "@/components/AppNav";
import Badge from "@/components/Badge";
import { api } from "@/lib/api";
import type {
  BenchmarkCoverageSeries,
  BenchmarkLevelImportResponse,
  BenchmarkLevelsResponse,
  BenchmarkMappingItem,
  BenchmarkMappingResponse,
  BenchmarkMappingSummary,
  BenchmarkMappingStatusSummary,
  KeywordMappingPreview,
  MappingFilePreview,
} from "@/lib/types";
import {
  keywordPreviewLabel,
  mappingImportLabel,
  setVisibleSchemeSelection,
  suggestionAcceptTargets,
  summarizeMappings,
  toggleSchemeSelection,
} from "@/lib/mappingTools";
import { formatFileSize, validateUploadFile } from "@/lib/upload";
import { SearchableSelect } from "@/components/SearchableSelect";

function MappingStatusBadge({ item }: { item: BenchmarkMappingItem }) {
  if (item.review_status === "reviewed") {
    return <Badge tone="blue">Reviewed</Badge>;
  }
  if (item.review_status === "needs_mapping") {
    return <Badge tone="amber">Needs mapping</Badge>;
  }
  return <Badge tone="amber">Needs review</Badge>;
}

function CoverageBadge({
  status,
}: {
  status: string;
}) {
  if (status === "covered") {
    return <Badge tone="green">Dates covered</Badge>;
  }
  if (status === "missing_dates") {
    return <Badge tone="amber">Missing dates</Badge>;
  }
  if (status === "no_levels") {
    return <Badge tone="red">No local levels</Badge>;
  }
  if (status === "no_required_dates") {
    return <Badge tone="slate">No required dates</Badge>;
  }
  if (status === "needs_mapping") {
    return <Badge tone="amber">Needs mapping</Badge>;
  }
  if (status === "needs_review") {
    return <Badge tone="amber">Needs review</Badge>;
  }
  if (status === "no_transactions") {
    return <Badge tone="slate">No transactions</Badge>;
  }
  return <Badge tone="slate">Not checked</Badge>;
}

function DateList({
  dates,
  empty,
  limit = 8,
}: {
  dates: string[];
  empty: string;
  limit?: number;
}) {
  if (dates.length === 0) {
    return <span className="text-parchment-400">{empty}</span>;
  }
  const visible = dates.slice(0, limit);
  return (
    <span>
      {visible.map((item) => formatDate(item)).join(", ")}
      {dates.length > visible.length ? (
        <details className="mt-1">
          <summary className="cursor-pointer text-copper-300">
            Show all {dates.length.toLocaleString("en-IN")} dates
          </summary>
          <span className="mt-1 block max-h-40 overflow-auto leading-5 text-parchment-400">
            {dates.map((item) => formatDate(item)).join(", ")}
          </span>
        </details>
      ) : null}
    </span>
  );
}

function CoverageSeriesCard({ item }: { item: BenchmarkCoverageSeries }) {
  const needsAttention =
    item.coverage_status === "missing_dates" ||
    item.coverage_status === "no_levels";
  return (
    <div
      className={
        needsAttention
          ? "rounded-xl border border-amber-400/30 bg-amber-400\\/[0.05] p-4"
          : "rounded-xl border border-warm-100/15 bg-parchment-50\\/[0.035] p-4"
      }
    >
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <p className="font-semibold text-parchment-100">{item.benchmark_name}</p>
          <p className="mt-1 text-[11px] text-parchment-400">
            {item.scheme_count.toLocaleString("en-IN")} scheme(s) ·{" "}
            {item.folio_count.toLocaleString("en-IN")} folio(s)
            {item.comparison_method
              ? ` · ${item.comparison_method.split("_").join(" ")}`
              : ""}
          </p>
        </div>
        <CoverageBadge status={item.coverage_status} />
      </div>
      <dl className="mt-3 space-y-1 text-xs">
        <div className="flex gap-2">
          <dt className="w-32 shrink-0 text-parchment-500">Required dates</dt>
          <dd className="text-parchment-300">
            {item.required_date_count.toLocaleString("en-IN")}
            {item.available_date_count
              ? ` · ${item.available_date_count.toLocaleString("en-IN")} local dates`
              : ""}
          </dd>
        </div>
        <div className="flex gap-2">
          <dt className="w-32 shrink-0 text-parchment-500">Valuation date</dt>
          <dd
            className={
              item.covers_valuation_date === false
                ? "font-medium text-rose-300"
                : "text-parchment-300"
            }
          >
            {item.covers_valuation_date === null
              ? "Not required"
              : item.covers_valuation_date
              ? "Covered"
              : "Missing"}
          </dd>
        </div>
        <div className="flex gap-2">
          <dt className="w-32 shrink-0 text-parchment-500">First transaction</dt>
          <dd
            className={
              item.covers_first_transaction === false
                ? "font-medium text-rose-300"
                : "text-parchment-300"
            }
          >
            {item.covers_first_transaction === null
              ? "Not required"
              : item.covers_first_transaction
              ? "Covered"
              : "Missing"}
          </dd>
        </div>
        <div className="flex gap-2">
          <dt className="w-32 shrink-0 text-parchment-500">Missing dates</dt>
          <dd className="min-w-0 text-parchment-300">
            <DateList
              dates={item.missing_dates}
              empty={
                item.required_date_count === 0
                  ? "No dated comparison flows"
                  : "None — all required dates covered"
              }
            />
          </dd>
        </div>
        {item.needs_review_count > 0 ? (
          <div className="flex gap-2">
            <dt className="w-32 shrink-0 text-parchment-500">Needs review</dt>
            <dd className="text-amber-300">
              {item.needs_review_count} mapped scheme(s) still need review
            </dd>
          </div>
        ) : null}
      </dl>
    </div>
  );
}

function SummaryCard({
  label,
  value,
  note,
  onClick,
}: {
  label: string;
  value: string | number;
  note?: string;
  onClick?: () => void;
}) {
  const Tag = onClick ? "button" : "div";
  return (
    <Tag
      type={onClick ? "button" : undefined}
      onClick={onClick}
      className={`glass-panel relative overflow-hidden px-5 py-4 transition-colors ${
        onClick
          ? "cursor-pointer hover:border-copper-400/30 hover:bg-parchment-50/10"
          : ""
      }`}
      aria-pressed={onClick ? false : undefined}
    >
      <span
        aria-hidden
        className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-copper-400/60 via-copper-400/10 to-transparent"
      />
      <p className="eyebrow">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-parchment-50">
        {typeof value === "number" ? value.toLocaleString("en-IN") : value}
      </p>
      {note && <p className="mt-1 text-[11px] text-parchment-400">{note}</p>}
    </Tag>
  );
}

function sourceLabel(source: string): string {
  switch (source) {
    case "manual":
      return "Manual review";
    case "auto":
      return "Automatic suggestion";
    case "bulk":
      return "Bulk applied";
    case "accepted_suggestion":
      return "Accepted suggestion";
    case "keyword_rule":
      return "Keyword rule";
    case "imported_file":
      return "Imported mapping file";
    default:
      return "No mapping";
  }
}

function confidenceBadgeClass(confidence: string): string {
  const base = "ml-1.5 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] font-medium";
  switch (confidence) {
    case "high":
      return base + " bg-emerald-400/20 text-emerald-300";
    case "medium":
      return base + " bg-amber-400/20 text-amber-300";
    default:
      return base + " bg-rose-400/20 text-rose-300";
  }
}

function formatDate(value: string | null): string {
  if (!value) return "Not available";
  return new Date(`${value.slice(0, 10)}T00:00:00`).toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function formatDateTime(value: string | null): string {
  if (!value) return "Not available";
  return new Date(value).toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function MappingRow({
  busy,
  item,
  onSave,
  onToggleSelected,
  options,
  selected,
}: {
  busy: boolean;
  item: BenchmarkMappingItem;
  onSave: (item: BenchmarkMappingItem, value: string) => void;
  onToggleSelected: (schemeId: number) => void;
  options: string[];
  selected: boolean;
}) {
  const [editValue, setEditValue] = useState(item.benchmark_name);

  const handleSave = () => {
    if (editValue.trim() && editValue !== item.benchmark_name) {
      onSave(item, editValue.trim());
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      handleSave();
    } else if (e.key === "Escape") {
      setEditValue(item.benchmark_name);
    }

  return (
    <tr
      className={
        "align-top transition-colors " +
        (selected ? "bg-copper-500/[0.07]" : "hover:bg-parchment-50/[0.035]")
      }
    >
      <td className="w-10 px-3 py-3">
        <input
          aria-label={`Select ${item.scheme_name}`}
          checked={selected}
          className="h-4 w-4 cursor-pointer accent-copper-500"
          onChange={() => onToggleSelected(item.scheme_id)}
          type="checkbox"
        />
      </td>
      <td className="max-w-[330px] px-4 py-4">
        <p className="font-medium text-parchment-100">{item.scheme_name}</p>
        <p className="mt-1 break-words font-mono text-[11px] leading-5 text-parchment-400">
          {item.normalized_scheme_name}
        </p>
      </td>
      <td className="px-4 py-4 text-right">
        <p className="tabular-nums text-sm text-parchment-200">
          {item.folio_count.toLocaleString("en-IN")}
        </p>
        <p className="text-[10px] uppercase tracking-[0.1em] text-parchment-500">
          {item.folio_count === 1 ? "folio" : "folios"}
        </p>
      </td>
      <td className="min-w-[280px] px-4 py-4">
        <SearchableSelect
          options={options}
          value={editValue}
          onChange={setEditValue}
          placeholder="Search benchmark…"
        />
        {item.suggested_benchmark && item.review_status !== "reviewed" && item.benchmark_name !== item.suggested_benchmark && (
          <div className="mt-2 rounded-lg border border-amber-400/25 bg-amber-400\\/[0.07] px-2.5 py-2">
            <p className="text-[11px] text-amber-200">
              Suggested: <strong className="font-semibold">{item.suggested_benchmark}</strong>
            </p>
            <p className="mt-0.5 text-[10px] leading-4 text-amber-200/70">
              {item.suggestion_keyword
                ? `Matched "${item.suggestion_keyword}" in the scheme name.`
                : `${item.suggestion_source ?? "Automatic suggestion"} from the import.`}
            </p>
            {item.suggestion_reason && (
              <p className="mt-0.5 text-[10px] leading-4 text-amber-200/60">
                Reason: {item.suggestion_reason}
                {item.suggestion_confidence && (
                  <span className={confidenceBadgeClass(item.suggestion_confidence)}>
                    {item.suggestion_confidence.toUpperCase()}
                  </span>
                )}
              </p>
            )}
          </div>
        )}
      </td>
      <td className="px-4 py-4">
        <MappingStatusBadge item={item} />
      </td>
      <td className="px-4 py-4 text-right">
        <button
          className="btn-primary whitespace-nowrap px-3 py-1.5 text-xs"
          disabled={busy}
          onClick={() => {
            if (editValue.trim() && editValue !== item.benchmark_name) {
              onSave(item, editValue.trim());
            }
          }}
          type="button"
        >
          Save
        </button>
      </td>
    </tr>
  );
}

function UnmappedMappingRow({
  busy,
  item,
  onSave,
  onToggleSelected,
  options,
  selected,
}: {
  busy: boolean;
  item: BenchmarkMappingItem;
  onSave: (schemeId: number, benchmarkName: string) => void;
  onToggleSelected: () => void;
  options: string[];
  selected: boolean;
}) {
  const [editValue, setEditValue] = useState(item.suggested_benchmark || "");

  const handleSave = () => {
    if (editValue.trim()) {
      onSave(item.scheme_id, editValue.trim());
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      handleSave();
    }
  };

  const saveDisabled = busy || !editValue.trim();

  return (
    <tr
      className={
        "align-top transition-colors " +
        (selected ? "bg-copper-500/[0.07]" : "hover:bg-parchment-50/[0.035]")
      }
    >
      <td className="w-10 px-3 py-3">
        <input
          aria-label={`Select ${item.scheme_name} for bulk mapping`}
          checked={selected}
          className="h-4 w-4 cursor-pointer accent-copper-500"
          onChange={onToggleSelected}
          type="checkbox"
        />
      </td>
      <td className="max-w-[330px] px-4 py-4">
        <p className="font-medium text-parchment-100">{item.scheme_name}</p>
        <p className="mt-1 break-words font-mono text-[11px] leading-5 text-parchment-400">
          {item.normalized_scheme_name}
        </p>
      </td>
      <td className="px-4 py-4 text-right">
        <p className="tabular-nums text-sm text-parchment-200">
          {item.folio_count.toLocaleString("en-IN")}
        </p>
        <p className="text-[10px] uppercase tracking-[0.1em] text-parchment-500">
          {item.folio_count === 1 ? "folio" : "folios"}
        </p>
      </td>
      <td className="min-w-[280px] px-4 py-4">
        <SearchableSelect
          options={options}
          value={editValue}
          onChange={setEditValue}
          placeholder="Search benchmark…"
        />
        {item.suggested_benchmark && item.review_status !== "reviewed" && item.benchmark_name !== item.suggested_benchmark && (
          <div className="mt-2 rounded-lg border border-amber-400/25 bg-amber-400\\/[0.07] px-2.5 py-2">
            <p className="text-[11px] text-amber-200">
              Suggested: <strong className="font-semibold">{item.suggested_benchmark}</strong>
            </p>
            <p className="mt-0.5 text-[10px] leading-4 text-amber-200/70">
              {item.suggestion_keyword
                ? `Matched "${item.suggestion_keyword}" in the scheme name.`
                : `${item.suggestion_source ?? "Automatic suggestion"} from the import.`}
            </p>
            {item.suggestion_reason && (
              <p className="mt-0.5 text-[10px] leading-4 text-amber-200/60">
                Reason: {item.suggestion_reason}
                {item.suggestion_confidence && (
                  <span className={confidenceBadgeClass(item.suggestion_confidence)}>
                    {item.suggestion_confidence.toUpperCase()}
                  </span>
                )}
              </p>
            )}
          </div>
        )}
      </td>
      <td className="px-4 py-4 text-right">
        <button
          className="btn-primary whitespace-nowrap px-3 py-1.5 text-xs"
          disabled={busy || !editValue.trim()}
          onClick={handleSave}
          type="button"
        >
          Save
        </button>
      </td>
    </tr>
  );
}

export default function BenchmarkClient() {
  console.log("[BenchmarkClient] Component body executing");
  const [mappings, setMappings] = useState<BenchmarkMappingResponse | null>(null);
  const [levels, setLevels] = useState<BenchmarkLevelsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [selectedSchemeIds, setSelectedSchemeIds] = useState<Set<number>>(
    new Set(),
  );

  const load = useCallback(async (showSpinner = true) => {
    console.log("[BenchmarkClient] load() called");
    if (showSpinner) setLoading(true);
    try {
      const [mappingData, levelData] = await Promise.all([
        api.benchmarkMappings(),
        api.benchmarkLevels(),
      ]);
      setMappings(mappingData);
      setLevels(levelData);
      setError(null);
    } catch (err) {
      if (err instanceof Error && err.message === "Request timed out") {
        setError("Request timed out. Make sure the local API is running at " + api.baseUrl + ".");
      } else {
        setError(
          err instanceof Error
            ? `${err.message}. Make sure the local API is running at ${api.baseUrl}.`
            : "Could not load benchmark settings.",
        );
      }
    } finally {
      if (showSpinner) setLoading(false);
    }
  }, []);

  useEffect(() => {
    console.log("[BenchmarkClient] useEffect running, calling load()");
    void load();
  }, [load]);

  const mappedMappings = useMemo(
    () =>
      (mappings?.mappings ?? []).filter(
        (item) => item.review_status !== "needs_mapping"
      ),
    [mappings],
  );

  const unmappedMappings = useMemo(
    () =>
      (mappings?.mappings ?? []).filter(
        (item) => item.review_status === "needs_mapping"
      ),
    [mappings],
  );

  const firstUnmappedId = unmappedMappings[0]?.scheme_id ?? null;

  const filteredMappedMappings = useMemo(() => {
    if (!mappings) return [];
    return mappedMappings;
  }, [mappedMappings]);

  const mappingSummary = mappings?.summary;
  const statusSummary = mappings?.status_summary;
  const levelSummaries = levels?.summaries ?? [];
  const visibleSchemeIds = filteredMappedMappings.map((item) => item.scheme_id);
  const allVisibleSelected =
    visibleSchemeIds.length > 0 &&
    visibleSchemeIds.every((schemeId) => selectedSchemeIds.has(schemeId));
  const selectedFolios = (mappings?.mappings ?? [])
    .filter((item) => selectedSchemeIds.has(item.scheme_id))
    .reduce((total, item) => total + item.folio_count, 0);
  const acceptSuggestionIds = useMemo(
    () =>
      suggestionAcceptTargets(
        selectedSchemeIds,
        selectedSchemeIds.size > 0
          ? (mappings?.mappings ?? [])
          : filteredMappedMappings,
      ),
    [filteredMappedMappings, mappings, selectedSchemeIds],
  );

  const unmappedSchemeIds = useMemo(
    () => unmappedMappings.map((item) => item.scheme_id),
    [unmappedMappings],
  );

  const unmappedAllSelected =
    unmappedMappings.length > 0 &&
    unmappedMappings.every((item) => unmappedSelected.has(item.scheme_id));

  const filteredUnmappedMappings = useMemo(() => {
    if (!mappings) return [];
    return unmappedMappings;
  }, [unmappedMappings]);

  async function handleSave(item: BenchmarkMappingItem, value: string) {
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      const result = await api.updateBenchmarkMapping(item.scheme_id, value);
      setMappings((current) =>
        mergeChangeResult(current, {
          mappings: (current?.mappings ?? []).map((row) =>
            row.scheme_id === result.mapping.scheme_id ? result.mapping : row
          ),
          available_benchmarks: result.available_benchmarks,
          summary: result.summary as BenchmarkMappingSummary,
          status_summary: result.status_summary,
          coverage: result.coverage,
        }),
      );
      setNotice(
        item.review_status === "reviewed"
          ? `Mapping saved for ${item.scheme_name}. Future comparisons will use the new benchmark.`
          : `Mapping saved for ${item.scheme_name}. The Needs Review badge was removed.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save the mapping.");
    } finally {
      setBusy(false);
    }
  }

  function movedLabel(result: {
    folios_moved_out_of_unmapped: number;
    unmapped_folios: number;
  }): string {
    const moved = result.folios_moved_out_of_unmapped.toLocaleString("en-IN");
    const remaining = result.unmapped_folios.toLocaleString("en-IN");
    return (
      `${moved} folio(s) moved out of Other / Unmapped. ` +
      `Unmapped folios remaining: ${remaining}.`
    );
  }

  function handleToggleSelected(schemeId: number) {
    setSelectedSchemeIds((current) =>
      toggleSchemeSelection(current, schemeId),
    );
  }

  async function handleUnmappedRowSave(schemeId: number, benchmarkName: string) {
    setBusy(true);
    setError(null);
    setNotice(null);
    setUnmappedRowEdit(null);
    try {
      const result = await api.updateBenchmarkMapping(schemeId, benchmarkName);
      setMappings((current) =>
        mergeChangeResult(current, {
          mappings: (current?.mappings ?? []).map((row) =>
            row.scheme_id === result.mapping.scheme_id ? result.mapping : row
          ),
          available_benchmarks: result.available_benchmarks,
          summary: result.summary as BenchmarkMappingSummary,
          status_summary: result.status_summary,
          coverage: result.coverage,
        }),
      );
      setNotice(
        `Mapping saved for ${result.mapping.scheme_name}. Moved to Mapped section.`,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save the mapping.");
    } finally {
      setBusy(false);
    }
  }

  async function handleRefreshBenchmarkLevels() {
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      const result = await api.refreshBenchmarkLevels(5);
      const stats = result.stats ?? { created: 0, updated: 0, skipped: 0 };
      setNotice(
        `TRI refresh: ${result.succeeded} succeeded, ${result.failed} failed, ${result.attempted} attempted. ` +
          `Date range: ${result.date_range.from} to ${result.date_range.to}. ` +
          `New levels: ${stats.created}, Updated: ${stats.updated}, skipped: ${stats.skipped}.` +
            (result.errors.length > 0
              ? ` Errors: ${result.errors.map((e: { error: string }) => e.error).join(", ")}`
              : ""),
      );
      await load(false);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not refresh benchmark levels.",
      );
    } finally {
      setBusy(false);
    }
  }

  function mergeChangeResult(
    current: BenchmarkMappingResponse | null,
    change: Partial<BenchmarkMappingResponse> & { updated_folios?: number; folios_moved_out_of_unmapped?: number; unmapped_folios?: number; updated_schemes?: number; accepted_schemes?: number; stats?: { created: number; updated: number; skipped: number } }
  ): BenchmarkMappingResponse {
    if (!current) return { mappings: [], available_benchmarks: [], summary: { schemes: 0, reviewed: 0, needs_review: 0, unmapped: 0 }, status_summary: { total_schemes: 0, mapped_schemes: 0, reviewed_schemes: 0, needs_review_schemes: 0, unmapped_schemes: 0, total_folios: 0, mapped_folios: 0, needs_review_folios: 0, unmapped_folios: 0, suggested_schemes: 0, suggested_folios: 0 }, coverage: { summary: { schemes_total: 0, schemes_needs_mapping: 0, schemes_needs_review: 0, schemes_covered: 0, schemes_missing_dates: 0, schemes_no_levels: 0, schemes_no_transactions: 0, series_total: 0, series_covered: 0, series_missing_dates: 0, series_no_required_dates: 0, valuation_date: null, valuation_date_missing_in: [], first_transaction_missing_in: [] }, schemes: [], series: [] } };
    return {
      ...current,
      mappings: change.mappings ?? current.mappings,
      available_benchmarks: change.available_benchmarks ?? current.available_benchmarks,
      summary: change.summary ?? current.summary,
      status_summary: change.status_summary ?? current.status_summary,
      coverage: change.coverage ?? current.coverage,
    };
  }

  // Mapped section content - TEMPORARILY SIMPLIFIED FOR DEBUGGING
  const renderMappedSection = () => <div>Debug: renderMappedSection simplified</div>;

  return (
    <main className="mx-auto w-full max-w-[1700px] px-4 py-6 sm:px-6 lg:px-8">
      <header className="mb-6">
        <div className="mb-3">
          <AppNav active="benchmarks" />
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl font-semibold tracking-tight text-parchment-50 sm:text-3xl">
            Benchmark Mapping & Data
          </h1>
          <span className="rounded-full bg-sage-500/10 px-2.5 py-1 text-[11px] font-semibold text-sage-300 ring-1 ring-inset ring-sage-500/25">
            Local only
          </span>
        </div>
        <p className="mt-2 max-w-4xl text-sm text-parchment-400">
          Review each scheme's benchmark. Automatic suggestions stay amber until
          you approve them. Nothing is fetched from the internet, and missing dates
          are never filled.
        </p>
      </header>

      {error && (
        <div className="mb-4 rounded-xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
          {error}
        </div>
      )}
      {notice && (
        <div className="mb-4 rounded-xl border border-copper-400/30 bg-copper-500/10 px-4 py-3 text-sm text-copper-200">
          {notice}
        </div>
      )}

      {loading && !mappings ? (
        <div className="panel p-10 text-center text-sm text-parchment-400">
          Loading local benchmark settings...
        </div>
      ) : (
        <div className="space-y-5">
          <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-6">
            <SummaryCard
              label="Total schemes"
              value={statusSummary?.total_schemes ?? 0}
              note={`${(statusSummary?.total_folios ?? 0).toLocaleString("en-IN")} folios in the latest snapshot`}
              onClick={() => document.getElementById("mapped-schemes")?.scrollIntoView({ behavior: "smooth" })}
            />
            <SummaryCard
              label="Mapped schemes"
              value={statusSummary?.mapped_schemes ?? 0}
              note={`${(statusSummary?.mapped_folios ?? 0).toLocaleString("en-IN")} folios use a benchmark`}
              onClick={() => document.getElementById("mapped-schemes")?.scrollIntoView({ behavior: "smooth" })}
            />
            <SummaryCard
              label="Needs review"
              value={statusSummary?.needs_review_schemes ?? 0}
              note={`${(statusSummary?.needs_review_folios ?? 0).toLocaleString("en-IN")} folios waiting for approval`}
              onClick={() => {
                document.getElementById("mapped-schemes")?.scrollIntoView({ behavior: "smooth" });
                setStatusFilter("needs_review");
              }}
            />
            <SummaryCard
              label="Unmapped schemes"
              value={statusSummary?.unmapped_schemes ?? 0}
              note="shown as Other / Unmapped"
              onClick={() => {
                document.getElementById("unmapped-schemes")?.scrollIntoView({ behavior: "smooth" });
                setStatusFilter("needs_mapping");
              }}
            />
            <SummaryCard
              label="Folios in unmapped schemes"
              value={statusSummary?.unmapped_folios ?? 0}
              note="move out of Other / Unmapped when mapped"
              onClick={() => {
                document.getElementById("unmapped-schemes")?.scrollIntoView({ behavior: "smooth" });
                setStatusFilter("needs_mapping");
              }}
            />
            <SummaryCard
              label="TRI data status"
              value={levels?.total_benchmarks ?? 0}
              note={
                levels?.total_benchmarks === 0
                  ? "No TRI data — click to refresh"
                  : `${(levels?.total_levels ?? 0).toLocaleString("en-IN")} dated levels · ${mappings?.coverage.summary.series_missing_dates ?? 0} with gaps`
              }
              onClick={() => document.getElementById("refresh-tri")?.scrollIntoView({ behavior: "smooth" })}
            />
          </section>

          <section id="mapped-schemes" className="panel overflow-hidden">
            <div className="flex flex-col gap-3 border-b border-warm-100/15 px-5 py-4 lg:flex-row lg:items-end lg:justify-between">
              <div>
                <h2 className="text-base font-semibold text-parchment-100">
                  A. Mapped Schemes & Folios
                </h2>
                <p className="mt-1 text-xs text-parchment-400">
                  Schemes and folios with a benchmark mapping. Review or change existing mappings.
                  {mappedMappings.length} mapped scheme(s) ·{" "}
                  {mappedMappings.reduce((sum, item) => sum + item.folio_count, 0).toLocaleString("en-IN")} folio(s) mapped
                </p>
              </div>

            {renderMappedSection()}
            </div>
          </section>

          <section id="unmapped-schemes" className="panel overflow-hidden">
            <div className="border-b border-warm-100/15 px-5 py-4">
              <h2 className="text-base font-semibold text-parchment-100">
                B. Unmapped Schemes & Folios
              </h2>
              <p className="mt-1 max-w-4xl text-xs text-parchment-400">
                Each row shows the scheme and its folios. Search for a benchmark in the row and click Save to map it.
                The scheme will move to Section A after saving.
              </p>
            </div>
            <div className="overflow-x-auto max-h-[45vh]">
              <table className="w-full min-w-[1380px] border-collapse text-left text-sm">
                <thead className="bg-ink-900/80 text-[11px] uppercase tracking-[0.14em] text-parchment-400">
                  <tr>
                    <th className="w-10 px-3 py-3"></th>
                    <th className="px-4 py-3 font-semibold">Scheme</th>
                    <th className="px-4 py-3 text-right font-semibold">Folios</th>
                    <th className="px-4 py-3 font-semibold">Benchmark mapping</th>
                    <th className="px-4 py-3 text-right font-semibold">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-warm-100/10">
                  {filteredUnmappedMappings.map((item) => (
                    <UnmappedMappingRow
                      busy={busy}
                      item={item}
                      key={item.scheme_id}
                      onSave={handleUnmappedRowSave}
                      options={mappings?.available_benchmarks ?? []}
                    />
                  ))}
                </tbody>
              </table>
              {filteredUnmappedMappings.length === 0 && (
                <p className="px-5 py-8 text-center text-sm text-parchment-400">
                  No unmapped schemes.
                </p>
              )}
            </div>
          </section>

          <section id="refresh-tri" className="panel overflow-hidden">
            <div className="flex flex-col gap-3 border-b border-warm-100/15 px-5 py-4 lg:flex-row lg:items-end lg:justify-between">
              <div>
                <h2 className="text-base font-semibold text-parchment-100">
                  3. Refresh TRI Data from NSE
                </h2>
                <p className="mt-1 max-w-4xl text-xs text-parchment-400">
                  Download the latest TRI levels from NSE for all configured benchmarks. Existing levels are skipped by
                  default. Re-importing the same date range will update levels with the latest data.
                </p>
              </div>
              <div className="flex flex-col gap-2 sm:flex-row">
                <SearchableSelect
                  label="Date range (days back)"
                  options={["5", "30", "90", "365"]}
                  value="5"
                  onChange={() => {}}
                  placeholder="5 days"
                />
                <button
                  className="btn-primary whitespace-nowrap px-3 py-2 text-xs"
                  disabled={busy}
                  onClick={() => void handleRefreshBenchmarkLevels()}
                  type="button"
                >
                  {busy ? "Refreshing…" : "Refresh TRI Data (5 days)"}
                </button>
              </div>
            </div>
          </section>
        </div>
      )}
    </main>
  );
}