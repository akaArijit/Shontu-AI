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
        "rounded-xl border border-rose-300 bg-rose-50",
      )}
    >
      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-rose-50 text-xl text-rose-600 ring-1 ring-inset ring-rose-200 mb-4">
        <AlertTriangle className="h-6 w-6" aria-hidden="true" />
      </div>
      <h3 className="text-base font-semibold text-rose-700">{title}</h3>
      <p className="mt-2 max-w-md text-sm leading-6 text-rose-600">{message}</p>
      {onRetry && (
        <button
          type="button"
          className="mt-4 btn-secondary"
          onClick={onRetry}
        >
          <RefreshCw className="h-4 w-4 mr-2" aria-hidden="true" />
          {retryLabel}
        </button>
      )}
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
        "flex items-start gap-3 rounded-xl border border-rose-300 bg-rose-50 px-4 py-3",
        "text-sm leading-5 text-rose-700",
        className,
      )}
    >
      <svg className="h-5 w-5 flex-shrink-0 mt-0.5 text-rose-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
      </svg>
      <p className="flex-1">{message}</p>
      {onDismiss && (
        <button
          type="button"
          className="text-rose-600 hover:text-rose-700"
          onClick={onDismiss}
          aria-label="Dismiss"
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      )}
    </div>
  );
}