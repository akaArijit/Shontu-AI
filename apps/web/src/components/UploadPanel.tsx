"use client";

import { useState } from "react";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/Card";
import { formatFileSize, MAX_UPLOAD_LABEL, validateUploadFile } from "@/lib/upload";

type FileSlot = "clients" | "folios" | "portfolio" | "transactions";

const SLOTS: {
  key: FileSlot;
  label: string;
  hint: string;
  fileNameHint: string;
  icon: React.ReactNode;
}[] = [
  {
    key: "clients",
    label: "Client Details",
    hint: "Client master used to identify and group folios.",
    fileNameHint: "Client Details-27-10-2026-...xlsx / .csv",
    icon: (
      <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
      </svg>
    ),
  },
  {
    key: "folios",
    label: "Folios",
    hint: "Folio, scheme, units and folio-level AUM.",
    fileNameHint: "Folios-27-10-2026-...xlsx / .csv",
    icon: (
      <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17a1 1 0 01-1 1H6a1 1 0 01-1-1v-2.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 19a2 2 0 002-2V7a2 2 0 00-2-2H8a2 2 0 00-2 2v10a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    key: "portfolio",
    label: "Portfolio Valuation",
    hint: "Client-level current value, gains and report date. The fixed 13-column CSV layout is accepted with a warning.",
    fileNameHint: "PortfolioValuationReportMF-27-10-2026-...xlsx / .csv",
    icon: (
      <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
  },
  {
    key: "transactions",
    label: "Transaction Statement",
    hint: "Dated purchases, SIPs, redemptions and switches for folio returns.",
    fileNameHint: "Transaction Statement for Mutual Funds-...xlsx / .csv",
    icon: (
      <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
      </svg>
    ),
  },
];

export default function UploadPanel({
  busy,
  hasData,
  onPreview,
  onDemo,
}: {
  busy: boolean;
  hasData: boolean;
  onPreview: (
    clients: File,
    folios: File,
    portfolio: File,
    transactions: File,
  ) => void;
  onDemo: () => void;
}) {
  const [files, setFiles] = useState<Record<FileSlot, File | null>>({
    clients: null,
    folios: null,
    portfolio: null,
    transactions: null,
  });

  const fileErrors = Object.fromEntries(
    SLOTS.map((slot) => [
      slot.key,
      files[slot.key] ? validateUploadFile(files[slot.key]!) : null,
    ]),
  ) as Record<FileSlot, string | null>;
  const hasFileError = Object.values(fileErrors).some(Boolean);
  const ready = Boolean(
    files.clients &&
      files.folios &&
      files.portfolio &&
      files.transactions &&
      !hasFileError,
  );
  const totalSize = Object.values(files).reduce(
    (total, file) => total + (file?.size ?? 0),
    0,
  );

  function setFile(key: FileSlot, file: File | null) {
    setFiles((current) => ({ ...current, [key]: file }));
  }

  return (
    <Card>
      <CardHeader className="px-4 py-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
          <div>
            <CardTitle className="text-base">Import the four InvestWell files</CardTitle>
            <CardDescription className="mt-1 text-darkgrey-500">
              Select the Client Details, Folios, Portfolio Valuation and Transaction
              Statement exports from the same export run. XLSX and CSV are accepted.
              All four are required here because transaction data drives folio returns.
              Nothing is saved until you review the preview and confirm it.
            </CardDescription>
          </div>
          <Button
            variant="secondary"
            disabled={busy}
            onClick={onDemo}
            title={
              busy
                ? "Wait for the current file operation to finish"
                : hasData
                  ? "Replace the local snapshot with demo data"
                  : "Load the local demo snapshot"
            }
          >
            {hasData ? "Replace with demo data" : "Load demo data"}
          </Button>
        </div>
      </CardHeader>
      <CardContent className="p-0 pt-4">
        <div className="px-4 grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          {SLOTS.map((slot) => (
            <label
              key={slot.key}
              className="card-default p-4 transition-colors"
            >
              <div className="flex items-start gap-3">
                <span className="flex-shrink-0 flex h-10 w-10 items-center justify-center rounded-lg bg-steelblue-50 text-steelblue-600">
                  {slot.icon}
                </span>
                <div className="flex-1 min-w-0">
                  <span className="block text-sm font-medium text-darkgrey-900">
                    {slot.label} <span className="text-steelblue-600">*</span>
                  </span>
                  <span className="mt-1 block text-xs text-darkgrey-500">{slot.hint}</span>
                </div>
              </div>
              <input
                className="mt-3 block w-full cursor-pointer rounded-lg border border-beige-300 bg-warmwhite-50 px-3 py-2 text-sm text-darkgrey-900 file:mr-3 file:rounded-md file:border-0 file:bg-steelblue-50 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-steelblue-700 hover:file:bg-steelblue-100"
                type="file"
                accept=".xlsx,.csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,text/csv"
                onChange={(event) => setFile(slot.key, event.target.files?.[0] ?? null)}
              />
              <span
                className="mt-2 block truncate text-xs text-darkgrey-500"
                title={files[slot.key]?.name ?? slot.fileNameHint}
              >
                {files[slot.key]?.name ?? slot.fileNameHint}
              </span>
              {files[slot.key] ? (
                <span className="mt-1 block text-[11px] text-darkgrey-500">
                  {formatFileSize(files[slot.key]!.size)}
                  {files[slot.key]!.size > 5 * 1024 * 1024
                    ? " · large file, processing may take longer"
                    : ""}
                </span>
              ) : null}
              {fileErrors[slot.key] ? (
                <span className="mt-2 block text-xs text-rose-600">
                  {fileErrors[slot.key]}
                </span>
              ) : null}
            </label>
          ))}
        </div>

        <div className="px-4 mt-4 flex flex-wrap items-center gap-3">
          <Button
            variant="primary"
            disabled={!ready || busy}
            onClick={() => {
              if (
                files.clients &&
                files.folios &&
                files.portfolio &&
                files.transactions
              ) {
                onPreview(
                  files.clients,
                  files.folios,
                  files.portfolio,
                  files.transactions,
                );
              }
            }}
            title={
              busy
                ? "Wait for the current file operation to finish"
                : hasFileError
                  ? "Fix the file selection errors first"
                  : ready
                    ? "Read the four selected files and show a preview"
                    : "Select all four files to enable preview"
            }
          >
            {busy ? "Processing files…" : "Preview import"}
          </Button>
          <span className="text-xs text-darkgrey-500">
            {totalSize > 0
              ? `${formatFileSize(totalSize)} selected · `
              : ""}
            Each file can be up to {MAX_UPLOAD_LABEL}. Original files are read in a
            streaming pass from temporary local storage and deleted afterwards.
          </span>
        </div>

        <p className="px-4 mt-3 text-xs text-darkgrey-500">
          Local-only: only whitelisted, parsed values are written to the private{" "}
          <code className="rounded bg-beige-200 px-1 py-0.5 text-darkgrey-600">
            data/local
          </code>{" "}
          folder. PAN, Aadhaar, contact, bank and KYC columns are ignored and never
          stored.
        </p>
      </CardContent>
    </Card>
  );
}