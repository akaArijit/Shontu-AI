"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Dialog, ConfirmDialog } from "@/components/ui/Dialog";
import { ToastContainer, useToast } from "@/components/ui/Toast";
import { Skeleton, SkeletonCard } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorState } from "@/components/ui/ErrorState";
import { Spinner } from "@/components/ui/LoadingState";
import AppNav from "@/components/AppNav";
import ImportProgress from "@/components/ImportProgress";
import PreviewPanel from "@/components/PreviewPanel";
import UploadPanel from "@/components/UploadPanel";
import { api } from "@/lib/api";
import type { DashboardResponse, PreviewResponse } from "@/lib/types";
import { validateUploadFile } from "@/lib/upload";

function formatDate(value: string | null): string {
  if (!value) return "Not available";
  return new Date(`${value}T00:00:00`).toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function formatCount(value: number): string {
  return value.toLocaleString("en-IN");
}

function formatCurrency(value: number | null): string {
  if (value === null) return "—";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);
}

function formatPercent(value: number | null): string {
  if (value === null) return "—";
  return `${value >= 0 ? "+" : ""}${value.toFixed(2)}%`;
}

function SnapshotStat({
  label,
  value,
  note,
  tone,
  onClick,
  active = false,
}: {
  label: string;
  value: string;
  note?: string;
  tone?: string;
  onClick?: () => void;
  active?: boolean;
}) {
  return (
    <div className="min-w-[116px]">
      <dt className="text-[10px] font-semibold uppercase tracking-[0.14em] text-darkgrey-500">
        {label}
      </dt>
      <dd className={`mt-1 text-sm font-semibold tabular-nums ${tone || "text-darkgrey-900"}`}>
        {value}
      </dd>
      {note && (
        <dd className="mt-0.5 text-[11px] text-darkgrey-400">{note}</dd>
      )}
    </div>
  );
}

export default function DashboardClient() {
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [preview, setPreview] = useState<PreviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [confirmDemo, setConfirmDemo] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [operation, setOperation] = useState<
    "preview" | "confirm" | "demo" | null
  >(null);
  const { toasts, addToast, removeToast } = useToast();

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.dashboard();
      setDashboard(data);
      setError(null);
    } catch (err) {
      setError(
        err instanceof Error
          ? `${err.message}. Make sure the local API is running at ${api.baseUrl}.`
          : "Could not load the dashboard.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    if (!confirmDemo) return;

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") setConfirmDemo(false);
    }

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [confirmDemo]);

  const showToast = (message: string, type: "success" | "error" | "warning" | "info" = "info") => {
    addToast(message, type);
  };

  const dismissToast = (id: number) => {
    removeToast(id);
  };

  async function handlePreview(
    clients: File,
    folios: File,
    portfolio: File,
    transactions: File,
  ) {
    const fileError = [clients, folios, portfolio, transactions]
      .map((file) => validateUploadFile(file))
      .find(Boolean);
    if (fileError) {
      setError(fileError);
      setNotice(null);
      return;
    }

    setBusy(true);
    setOperation("preview");
    setError(null);
    setNotice(null);
    try {
      const formData = new FormData();
      formData.append("clients_file", clients);
      formData.append("folios_file", folios);
      formData.append("portfolio_file", portfolio);
      formData.append("transactions_file", transactions);
      const result = await api.previewImport(formData);
      setPreview(result);
      const skipped =
        result.counts.clients_skipped +
        result.counts.folios_skipped +
        result.counts.portfolio_skipped +
        result.counts.transaction_skipped;
      setNotice(
        result.can_confirm
          ? `Preview ready: ${result.counts.transactions_imported.toLocaleString(
              "en-IN",
            )} transaction(s) matched or retained, ${skipped.toLocaleString(
              "en-IN",
            )} skipped row(s). Review the file summary and issues before confirming.`
          : "Preview has blocking errors. Fix the files and try again.",
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not preview these files.",
      );
    } finally {
      setBusy(false);
      setOperation(null);
    }
  }

  async function handleConfirm() {
    if (!preview) return;
    setBusy(true);
    setOperation("confirm");
    setError(null);
    try {
      const result = await api.confirmImport(preview.import_id);
      setPreview(null);
      setNotice(
        `Snapshot saved: ${result.imported.clients} client(s), ${result.imported.folios} folio(s), ${result.imported.portfolio_rows} portfolio row(s), ${result.imported.transactions} transaction(s). ${result.imported.needs_review} benchmark mapping${result.imported.needs_review === 1 ? "" : "s"} ${result.imported.needs_review === 1 ? "needs" : "need"} review; ${result.reconciliation_warnings} reconciliation warning${result.reconciliation_warnings === 1 ? "" : "s"}.`,
      );
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not confirm the import.");
    } finally {
      setBusy(false);
      setOperation(null);
    }
  }

  async function loadDemo(replace: boolean) {
    setBusy(true);
    setOperation("demo");
    setError(null);
    setNotice(null);
    try {
      const result = await api.loadDemo(replace);
      setPreview(null);
      showToast(
        `Demo data loaded successfully: ${result.imported.clients} clients, ${result.imported.folios} folios, ${result.imported.portfolio_rows} portfolio rows, ${result.imported.transactions} transactions. ${result.imported.needs_review} mappings need review.`,
        "success",
      );
      await refresh();
    } catch (err) {
      showToast(
        err instanceof Error ? err.message : "Could not load demo data.",
        "error",
      );
    } finally {
      setBusy(false);
      setOperation(null);
    }
  }

  async function resetData() {
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await api.resetData();
      setPreview(null);
      window.location.reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete data.");
    } finally {
      setBusy(false);
      setConfirmDelete(false);
    }
  }

  function handleDemo() {
    const hasData = (dashboard?.summary.folios ?? 0) > 0;
    if (hasData) {
      setConfirmDemo(true);
      return;
    }
    void loadDemo(false);
  }

  const summary = dashboard?.summary;
  const hasData = (summary?.folios ?? 0) > 0;
  const mappingsReady = summary?.benchmark_reviewed ?? 0;
  const mappingsNeedReview = summary?.needs_review ?? 0;
  const warnings: string[] = [];

  if (hasData && summary) {
    if (mappingsNeedReview > 0) {
      warnings.push(
        `${mappingsNeedReview} benchmark mapping${mappingsNeedReview === 1 ? "" : "s"} still ${mappingsNeedReview === 1 ? "needs" : "need"} review.`,
      );
    }
    if (summary.benchmark_levels_missing > 0) {
      warnings.push(
        `${summary.benchmark_levels_missing} folio${summary.benchmark_levels_missing === 1 ? "" : "s"} ${summary.benchmark_levels_missing === 1 ? "has" : "have"} reviewed mapping but incomplete local benchmark dates. Open Benchmark Data to see the exact missing dates.`,
      );
    }
    if (summary.unmatched_folios > 0) {
      warnings.push(
        `${summary.unmatched_folios} folio${summary.unmatched_folios === 1 ? "" : "s"} could not be matched to a client.`,
      );
    }
    if (summary.reconciliation_warnings > 0) {
      warnings.push(
        `${summary.reconciliation_warnings} reconciliation warning${summary.reconciliation_warnings === 1 ? "" : "s"} ${summary.reconciliation_warnings === 1 ? "remains" : "remain"}.`,
      );
    }
  }

  // Dashboard Skeleton for loading state
  const DashboardSkeleton = () => (
    <main className="page-container space-y-5 animate-fade-in">
      <header className="mb-6">
        <Skeleton variant="rectangular" width="200" height="24" className="mb-3" />
        <Skeleton variant="rectangular" width="300" height="32" className="mb-2" />
        <Skeleton variant="text" lines={2} />
      </header>
      <SkeletonCard lines={4} />
      <SkeletonCard lines={3} />
      <SkeletonCard lines={3} />
    </main>
  );

  if (loading && !dashboard) {
    return <DashboardSkeleton />;
  }

  return (
    <main className="page-container">
      <header className="mb-6 animate-slide-up">
        <div className="mb-3">
          <AppNav active="upload" />
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl font-semibold tracking-tight text-darkgrey-900 sm:text-3xl">
            MFD Portfolio Dashboard
          </h1>
          <Badge tone="info" size="sm">
            Local only
          </Badge>
        </div>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-darkgrey-500">
          Upload the four InvestWell exports, review the snapshot, then open the
          benchmark graph. Detailed portfolio analytics stay in InvestWell; this
          app keeps only the local import and graph workflow.
        </p>
      </header>

      {error && (
        <ErrorState
          message={error}
          className="mb-4 animate-slide-up"
        />
      )}
      {notice && (
        <div className="mb-4 rounded-xl border border-steelblue-400/25 bg-steelblue-400/[0.08] px-4 py-3 text-sm text-steelblue-700 animate-slide-up">
          {notice}
        </div>
      )}

      {operation && (
        <div className="mb-4 animate-slide-up">
          <ImportProgress kind={operation} />
        </div>
      )}

      <div className="space-y-5 animate-fade-in">
        <Card className="p-5">
          <CardHeader>
            <span className="eyebrow">Current snapshot</span>
            <div className="mt-1.5 flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <CardTitle className="text-xl">
                  {loading && !dashboard
                    ? "Checking local snapshot…"
                    : hasData
                      ? "Snapshot ready"
                      : "No snapshot imported"}
                </CardTitle>
                <Badge
                  tone={hasData ? "info" : "neutral"}
                  size="sm"
                >
                  {hasData ? "Graph available" : "Upload required"}
                </Badge>
              </div>
              {hasData && (
                <div className="flex shrink-0 flex-wrap gap-2">
                  <Link href="/graph">
                    <Button variant="primary" size="sm">
                      Open Graph
                    </Button>
                  </Link>
                  <Link href="/benchmarks">
                    <Button variant="secondary" size="sm">
                      Benchmark Data
                    </Button>
                  </Link>
                </div>
              )}
            </div>
          </CardHeader>
          <CardDescription className="mt-2 max-w-2xl text-sm leading-6 text-parchment-400">
            {hasData
              ? `Latest valuation date: ${formatDate(dashboard?.meta.valuation_date ?? null)}. The graph uses the reviewed mappings and locally imported benchmark levels.`
              : "Import all four files below, or load the demo snapshot to explore the graph. Nothing leaves this laptop."}
          </CardDescription>

          {hasData && summary && (
            <CardContent className="mt-5 pt-4 border-t border-beige-300">
              <dl className="flex flex-wrap gap-x-8 gap-y-4">
                <SnapshotStat
                  label="Clients"
                  value={formatCount(summary.clients)}
                />
                <SnapshotStat
                  label="Folios"
                  value={formatCount(summary.folios)}
                />
                <SnapshotStat
                  label="Transactions"
                  value={formatCount(summary.transactions)}
                />
                <SnapshotStat
                  label="Total Invested"
                  value={formatCurrency(summary.total_gross_invested ?? summary.total_net_invested ?? null)}
                />
                <SnapshotStat
                  label="Current Value"
                  value={formatCurrency(summary.total_current_value ?? null)}
                  tone="text-emerald-300"
                />
                <SnapshotStat
                  label="Total Gain/Loss"
                  value={
                    summary.total_current_value !== null && summary.total_net_invested !== null
                      ? formatCurrency(summary.total_current_value - summary.total_net_invested)
                      : "—"
                  }
                  tone={
                    summary.total_current_value !== null && summary.total_net_invested !== null &&
                    summary.total_current_value > summary.total_net_invested
                      ? "text-emerald-300"
                      : "text-rose-300"
                  }
                />
                <SnapshotStat
                  label="Mappings reviewed"
                  note={
                    mappingsNeedReview > 0
                      ? `${mappingsNeedReview} ${mappingsNeedReview === 1 ? "needs" : "need"} review`
                      : "All reviewed"
                  }
                  value={formatCount(mappingsReady)}
                />
                <SnapshotStat
                  label="Comparisons ready"
                  note="Folios with a local comparison"
                  value={formatCount(summary.benchmark_comparisons_available)}
                />
              </dl>
            </CardContent>
          )}

          {warnings.length > 0 && (
            <div className="mt-4 rounded-xl border border-amber-400/25 bg-amber-400/[0.06] px-3.5 py-3 text-xs text-amber-900 animate-slide-up">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="font-semibold text-amber-700">Needs attention</p>
                {mappingsNeedReview > 0 && (
                  <Link
                    className="font-medium text-steelblue-600 underline decoration-steelblue-400/40 underline-offset-2 hover:text-steelblue-700"
                    href="/benchmarks"
                  >
                    Review benchmark data
                  </Link>
                )}
              </div>
              <ul className="mt-1.5 space-y-1 text-amber-800/80">
                {warnings.map((warning) => (
                  <li key={warning}>• {warning}</li>
                ))}
              </ul>
            </div>
          )}
        </Card>

        <UploadPanel
          busy={busy}
          hasData={hasData}
          onDemo={handleDemo}
          onPreview={handlePreview}
        />

        {hasData && (
          <Card className="p-5 border border-rose-400/25 bg-rose-500/[0.04]">
            <CardHeader>
              <CardTitle className="text-base text-rose-700">Danger zone</CardTitle>
              <CardDescription className="text-sm text-rose-600/80">
                This permanently deletes the current local snapshot (clients, folios,
                transactions, portfolio valuation, scheme mappings and benchmark
                levels). It cannot be undone.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button
                variant="danger"
                disabled={busy}
                onClick={() => setConfirmDelete(true)}
                type="button"
                className="self-start"
              >
                Delete current data
              </Button>
            </CardContent>
          </Card>
        )}

        {preview && (
          <PreviewPanel
            busy={busy}
            onCancel={() => setPreview(null)}
            onConfirm={handleConfirm}
            preview={preview}
          />
        )}
      </div>

      <footer className="mt-8 border-t border-beige-300 pt-4 text-xs leading-5 text-darkgrey-400">
        Data stays in{" "}
        <code className="rounded bg-beige-200 px-1 py-0.5 text-darkgrey-600">
          data/local/mfd.sqlite3
        </code>
        . Original XLSX/CSV files are not retained, and no data is sent to a
        cloud service.
      </footer>

      <ConfirmDialog
        open={confirmDemo}
        onClose={() => setConfirmDemo(false)}
        onConfirm={() => void loadDemo(true)}
        title="Replace local snapshot?"
        message="Loading demo data will replace all currently imported local data with the synthetic demo snapshot. This cannot be undone."
        confirmText="Replace with demo"
        cancelText="Cancel"
        variant="primary"
        loading={busy}
      />

      <ConfirmDialog
        open={confirmDelete}
        onClose={() => setConfirmDelete(false)}
        onConfirm={resetData}
        title="Delete current data?"
        message="This will permanently delete the current local dashboard data. This cannot be undone."
        confirmText="Delete current data"
        cancelText="Cancel"
        variant="danger"
        loading={busy}
      />

      <ToastContainer toasts={toasts} onClose={dismissToast} />
    </main>
  );
}