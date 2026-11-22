"use client";

import { useState } from "react";

export default function PrivacyBanner() {
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  return (
    <div
      className="fixed top-0 left-0 right-0 z-40 bg-amber-50/95 border-b border-amber-300/40 backdrop-blur-sm"
      role="status"
      aria-live="polite"
    >
      <div className="mx-auto max-w-[1700px] px-4 py-2.5 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5 text-[11px] leading-5 text-amber-800">
            <span className="shrink-0 rounded-full bg-amber-400 px-1.5 py-0.5 text-[9px] font-bold text-amber-50 ring-1 ring-inset ring-amber-400/30">
              Local only
            </span>
            <span>
              This dashboard runs entirely on your laptop. No data leaves this device. InvestWell
              exports are processed locally and stored in a SQLite database in
              <code className="rounded bg-amber-300/30 px-1 text-amber-900 font-mono">
                data/local/mfd.sqlite3
              </code>
              . Original XLSX/CSV files are deleted after import.
            </span>
          </div>
          <button
            type="button"
            onClick={() => setDismissed(true)}
            className="shrink-0 rounded-md p-1.5 text-amber-600 hover:bg-amber-300/30 transition-colors"
            aria-label="Dismiss privacy notice"
            title="Dismiss"
          >
            <svg
              className="h-4 w-4"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <line x1={18} y1={6} x2={6} y2={18} />
              <line x1={6} y1={6} x2={18} y2={18} />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}