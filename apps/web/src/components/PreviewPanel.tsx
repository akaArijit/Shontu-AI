"use client";

import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { Tooltip } from "@/components/ui/Tooltip";
import type {
  FileReport,
  ImportIssue,
  PreviewResponse,
  SectionDetails,
} from "@/lib/types";

function formatDate(value: string | null): string {
  if (!value) return "Not found";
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

function SectionMapping({
  title,
  details,
}: {
  title: string;
  details: SectionDetails | null;
}) {
  if (!details || details.not_supplied) {
    return (
      <Card variant="muted" className="p-4">
        <CardTitle className="text-sm">{title}</CardTitle>
        <CardDescription className="mt-1 text-xs">Not supplied.</CardDescription>
      </Card>
    );
  }

  return (
    <Card variant="muted" className="p-4">
      <CardHeader className="px-0 pb-0">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <CardTitle className="text-sm">{title}</CardTitle>
          {details.missing_required.length > 0 ? (
            <Badge tone="danger">Missing required columns</Badge>
          ) : details.headerless ? (
            <Badge tone="warning">Fixed 13-column layout</Badge>
          ) : (
            <Badge tone="info">Required columns found</Badge>
          )}
        </div>
        <CardDescription className="mt-1 text-[11px]">
          {details.headerless ? "Header row: not supplied" : `Sheet: ${details.sheet ?? "not found"}`}
          {details.header_row ? ` · header row ${details.header_row}` : ""}
          {details.source_kind ? ` · ${details.source_kind.toUpperCase()}` : ""}
        </CardDescription>
      </CardHeader>
      <CardContent className="px-0 pt-2">
        {details.layout_warning && (
          <div className="mt-2 text-xs text-amber-300">{details.layout_warning}</div>
        )}
        <dl className="mt-3 max-h-48 space-y-1 overflow-auto text-xs">
          {Object.entries(details.mapping).map(([internal, source]) => (
            <div key={internal} className="flex gap-1">
              <dt className="min-w-[120px] font-medium text-parchment-400">{internal}:</dt>
              <dd className="truncate text-parchment-400">{source}</dd>
            </div>
          ))}
        </dl>
        {details.missing_required.length > 0 && (
          <p className="mt-3 text-xs font-medium text-rose-300">
            Missing: {details.missing_required.join(", ")}
          </p>
        )}
        {details.ignored_sensitive_columns.length > 0 && (
          <p className="mt-2 text-xs text-amber-300">
            Ignored sensitive columns: {details.ignored_sensitive_columns.join(", ")}
          </p>
        )}
        {details.unmapped_columns.length > 0 && (
          <p className="mt-2 text-xs text-parchment-400">
            Other columns: {details.unmapped_columns.join(", ")}
          </p>
        )}
      </CardContent>
    </Card>
  );
}

function IssueList({
  issues,
  total,
}: {
  issues: ImportIssue[];
  total: number;
}) {
  if (issues.length === 0) {
    return <p className="mt-2 text-xs text-parchment-400">No row issues detected.</p>;
  }
  return (
    <ul className="mt-2 max-h-72 space-y-2 overflow-auto text-xs">
      {issues.slice(0, 100).map((item, index) => (
        <li
          key={`${item.file_type}-${item.row_number}-${index}`}
          className={
            item.severity === "error"
              ? "text-rose-300"
              : item.severity === "warning"
                ? "text-amber-300"
                : "text-parchment-400"
          }
        >
          <span className="font-medium">
            {item.file_type}
            {item.row_number ? ` · row ${item.row_number}` : ""}
          </span>
          {item.field ? ` · ${item.field}` : ""}: {item.message}
        </li>
      ))}
      {total > 100 && (
        <li className="text-parchment-400">
          Showing 100 of {total.toLocaleString("en-IN")} issues. The stored
          preview and row counts include every issue.
        </li>
      )}
    </ul>
  );
}

function FileReportTable({
  reports,
}: {
  reports: Record<string, FileReport>;
}) {
  const rows = ["clients", "folios", "portfolio", "transactions"]
    .map((key) => reports[key])
    .filter(Boolean);
  if (rows.length === 0) return null;

  return (
    <Card className="mt-4 overflow-hidden">
      <CardContent className="p-0">
        <table className="min-w-full text-left text-xs">
          <thead className="bg-parchment-50/[0.04] text-[10px] uppercase tracking-[0.12em] text-parchment-500">
            <tr>
              <th className="px-3 py-2 font-semibold">File</th>
              <th className="px-3 py-2 text-right font-semibold">Rows read</th>
              <th className="px-3 py-2 text-right font-semibold">Imported</th>
              <th className="px-3 py-2 text-right font-semibold">Matched</th>
              <th className="px-3 py-2 text-right font-semibold">Skipped</th>
              <th className="px-3 py-2 font-semibold">Reasons and warnings</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-warm-100/10 text-parchment-300">
            {rows.map((report) => {
              const reasons = report.reasons
                .map((reason) => `${reason.count.toLocaleString("en-IN")} ${reason.label}`)
                .join(", ");
              const retained =
                report.invalid_date_rows || report.invalid_number_rows
                  ? [
                      report.invalid_date_rows
                        ? `${report.invalid_date_rows.toLocaleString("en-IN")} row(s) with unreadable dates`
                        : null,
                      report.invalid_number_rows
                        ? `${report.invalid_number_rows.toLocaleString("en-IN")} row(s) with unreadable amounts/numbers`
                        : null,
                    ]
                      .filter(Boolean)
                      .join(", ")
                  : "";
              return (
                <tr key={report.file_type}>
                  <td className="px-3 py-2">
                    <span className="font-medium text-parchment-200">{report.label}</span>
                    <span className="mt-1 block">
                      {report.supplied ? (
                        report.header_ok ? (
                          <Badge tone="info">Headers found</Badge>
                        ) : (
                          <Badge tone="danger">Headers missing</Badge>
                        )
                      ) : (
                        <Badge tone="neutral">Not supplied</Badge>
                      )}
                    </span>
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {report.rows_read.toLocaleString("en-IN")}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {report.imported_rows.toLocaleString("en-IN")}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {report.matched_rows === null
                      ? "—"
                      : report.matched_rows.toLocaleString("en-IN")}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {report.skipped_rows.toLocaleString("en-IN")}
                  </td>
                  <td className="px-3 py-2">
                    {report.message}
                    {reasons ? (
                      <span className="mt-1 block text-parchment-400">
                        Skipped: {reasons}.
                      </span>
                    ) : null}
                    {retained ? (
                      <span className="mt-1 block text-amber-300">
                        Retained for review: {retained}. These are excluded from
                        calculations and shown as Not available.
                      </span>
                    ) : null}
                    {report.unmatched_rows ? (
                      <span className="mt-1 block text-amber-300">
                        {report.unmatched_rows.toLocaleString("en-IN")} row(s)
                        could not be matched to a client or folio.
                      </span>
                    ) : null}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </CardContent>
    </Card>
  );
}

export default function PreviewPanel({
  preview,
  busy,
  onConfirm,
  onCancel,
}: {
  preview: PreviewResponse;
  busy: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  const { counts, file_reports: fileReports, client_matching: matching } = preview;

  const countCards = [
    ["Clients", counts.clients_imported, fileReports.clients?.rows_read ?? null],
    ["Folios", counts.folios_imported, fileReports.folios?.rows_read ?? null],
    [
      "Portfolio rows",
      counts.portfolio_imported,
      fileReports.portfolio?.rows_read ?? null,
    ],
    [
      "Transactions",
      counts.transactions_imported,
      fileReports.transactions?.rows_read ?? null,
    ],
    ["Needs review", counts.needs_review, counts.schemes],
    ["Unmatched folios", counts.unmatched_folios, null],
    ["Unmatched transactions", counts.transactions_unmatched, null],
    ["Switch reviews", counts.switch_reviews, null],
    ["Reconciliation warnings", counts.reconciliation_warnings, null],
  ];

  return (
    <Card className="border-copper-400/25 bg-ink-800 p-5">
      <CardHeader className="px-0 pb-0">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <CardTitle className="text-base">Review before saving</CardTitle>
            <CardDescription className="mt-1">
              No data has been saved yet. Check the detected columns, valuation date
              and skipped rows. Confirming replaces the current local snapshot.
            </CardDescription>
          </div>
          <Badge tone={preview.can_confirm ? "success" : "danger"}>
            {preview.can_confirm ? "Ready to import" : "Fix the files first"}
          </Badge>
        </div>

        <Card className="mt-4 p-3 text-sm" variant="muted">
          <span className="font-medium text-parchment-200">Valuation date: </span>
          <span className="text-parchment-300">{formatDate(preview.report_date)}</span>
          <span className="ml-2 text-xs text-parchment-400">
            from the Portfolio Valuation report date
          </span>
        </Card>
      </CardHeader>
      <CardContent className="px-0 pt-4">
        <div className="mt-3 grid gap-3 lg:grid-cols-2">
          <div
            className={
              preview.export_run.status === "review"
                ? "rounded-xl border border-amber-400/30 bg-amber-400/[0.06] p-3 text-xs text-amber-200"
                : "panel-muted p-3 text-xs text-parchment-400"
            }
          >
            <p className="font-semibold text-parchment-200">Export run check</p>
            <p className="mt-1">{preview.export_run.message}</p>
          </div>
          <div
            className={
              matching.status === "review"
                ? "rounded-xl border border-amber-400/30 bg-amber-400/[0.06] p-3 text-xs text-amber-200"
                : "panel-muted p-3 text-xs text-parchment-400"
            }
          >
            <p className="font-semibold text-parchment-200">Client matching</p>
            <p className="mt-1">{matching.message}</p>
            <p className="mt-1">
              Folios {matching.folios.matched ?? 0}/{matching.folios.total} ·
              Portfolio {matching.portfolio.matched ?? 0}/
              {matching.portfolio.total}
              {matching.transactions
                ? ` · Transactions ${matching.transactions.matched ?? 0}/${matching.transactions.total}`
                : ""}
            </p>
          </div>
        </div>

        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          {countCards.map(([label, imported, total]) => (
            <Card variant="muted" key={String(label)} className="p-3">
              <p className="eyebrow">{label}</p>
              <p className="mt-1 text-xl font-semibold text-parchment-100">{imported}</p>
              {total !== null && (
                <p className="mt-1 text-[11px] text-parchment-400">of {total} rows</p>
              )}
            </Card>
          ))}
        </div>

        <FileReportTable reports={fileReports} />

        <div className="mt-4 grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          <SectionMapping
            title="Client Details columns"
            details={preview.detected_columns.clients}
          />
          <SectionMapping
            title="Folios columns"
            details={preview.detected_columns.folios}
          />
          <SectionMapping
            title="Portfolio Valuation columns"
            details={preview.detected_columns.portfolio}
          />
          <SectionMapping
            title="Transaction Statement columns"
            details={preview.detected_columns.transactions}
          />
        </div>

        <div className="mt-4 grid gap-3 lg:grid-cols-2">
          <Card variant="muted" className="p-4">
            <CardTitle className="text-sm">Rows needing attention</CardTitle>
            <IssueList
              issues={preview.issues}
              total={preview.issue_count ?? preview.issues.length}
            />
          </Card>
          <Card variant="muted" className="p-4">
            <CardTitle className="text-sm">What will be saved</CardTitle>
            <ul className="mt-2 space-y-1 text-xs text-parchment-400">
              {preview.warnings.map((warning, index) => (
                <li key={`${warning}-${index}`}>• {warning}</li>
              ))}
            </ul>
            {preview.sample_folios.length > 0 && (
              <div className="mt-3 border-t border-warm-100/15 pt-2">
                <p className="eyebrow">Sample folios</p>
                <ul className="mt-1 space-y-1 text-xs text-parchment-400">
                  {preview.sample_folios.slice(0, 5).map((folio, index) => (
                    <li key={`${folio.folio_number}-${index}`}>
                      {folio.folio_number} · {folio.scheme_name} ·{" "}
                      {folio.client_name}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {counts.errors > 0 && (
              <p className="mt-3 text-xs font-medium text-rose-300">
                {counts.errors.toLocaleString("en-IN")} blocking error(s) must be
                fixed before confirming.
              </p>
            )}
          </Card>
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <Button
            variant="primary"
            disabled={!preview.can_confirm || busy}
            onClick={onConfirm}
            title={
              busy
                ? "Wait for the current import to finish"
                : preview.can_confirm
                  ? "Save this preview and replace the current local snapshot"
                  : "Fix the blocking file errors before confirming"
            }
          >
            {busy ? "Saving…" : "Confirm import and replace snapshot"}
          </Button>
          <Button
            variant="secondary"
            disabled={busy}
            onClick={onCancel}
            title={
              busy
                ? "Wait for the current import to finish"
                : "Discard this preview without saving"
            }
          >
            Cancel
          </Button>
          <span className="text-xs text-parchment-400">
            Preview ID:{" "}
            <span className="font-mono text-parchment-400">{preview.import_id.slice(0, 12)}…</span>
          </span>
        </div>
      </CardContent>
    </Card>
  );
}