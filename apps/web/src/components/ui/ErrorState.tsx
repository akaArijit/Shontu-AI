"use client";

import { type ReactNode } from "react";
import { clsx } from "clsx";
import { RefreshCw, AlertTriangle } from "lucide-react";

interface ErrorStateProps {
  title?: string;
  message: string;
  onRetry?: () => void;
  retryLabel?: string;
  className?: string;
}

export function ErrorState({
  title = "Something went wrong",
  message,
  onRetry,
  retryLabel = "Try again",
  className = "",
}: ErrorStateProps) {
  return (
    <div
      className={clsx(
        "flex flex-col items-center justify-center text-center py-12 px-4",
        "rounded-xl border border-rose-400/30 bg-rose-500/[0.05]",
      )}
    >
      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-rose-400/10 text-xl text-rose-300 ring-1 ring-inset ring-rose-400/25 mb-4">
        <AlertTriangle className="h-6 w-6" aria-hidden="true" />
      </div>
      <h3 className="text-base font-semibold text-rose-200">{title}</h3>
      <p className="mt-2 max-w-md text-sm leading-6 text-rose-100">{message}</p>
      { /* Retry button */ }
    </div>
  );
}

export function InlineError({
  message,
  onDismiss,
  className = "",
}: {
  message: string;
  onDismiss?: () => void;
  className?: string;
}) {
  return (
    <div
      className={clsx(
        "flex items-start gap-3 rounded-xl border border-rose-400/30 bg-rose-500/[0.05] px-4 py-3",
        "text-sm leading-5 text-rose-100",
      )}
    >
      <svg className="h-5 w-5 flex-shrink-0 mt-0.5 text-rose-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
      </svg>
      <p className="flex-1">{message}</p>
      { /* Dismiss button if onDismiss provided */ }
    </div>
  );
}