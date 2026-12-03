"use client";

import { clsx } from "clsx";

interface SpinnerProps {
  size?: "sm" | "md" | "lg";
  className?: string;
}

export function Spinner({ size = "md", className = "" }: SpinnerProps) {
  const sizeClasses = {
    sm: "h-4 w-4",
    md: "h-6 w-6",
    lg: "h-8 w-8",
  };

  return (
    <svg
      className={clsx("animate-spin text-steelblue-500", className)}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      aria-hidden="true"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      />
    </svg>
  );
}

interface LoadingOverlayProps {
  message?: string;
  className?: string;
}

export function LoadingOverlay({ message = "Loading…", className = "" }: LoadingOverlayProps) {
  return (
    <div
      className={clsx(
        "fixed inset-0 z-50 flex items-center justify-center bg-beige-100/95 backdrop-blur-sm",
        className,
      )}
      role="status"
      aria-live="polite"
      aria-label={message}
    >
      <div className="flex flex-col items-center gap-4">
        <Spinner size="lg" />
        <p className="text-sm text-darkgrey-500">{message}</p>
      </div>
    </div>
  );
}

interface InlineLoadingProps {
  size?: "sm" | "md" | "lg";
  className?: string;
}

export function InlineLoading({ size = "md", className = "" }: InlineLoadingProps) {
  return (
    <span className={clsx("inline-flex items-center justify-center", "h-6 w-6")}>
      <Spinner size={size} className={className} />
    </span>
  );
}

export function ButtonLoading({ className = "" }: { className?: string }) {
  return (
    <span className={clsx("inline-flex items-center gap-2", className)}>
      <Spinner size="sm" />
      <span className="text-sm font-medium">Loading…</span>
    </span>
  );
}

export function PageLoading({ className = "" }: { className?: string }) {
  return (
    <div
      className={clsx(
        "fixed inset-0 z-50 flex items-center justify-center bg-beige-100/95 backdrop-blur-sm",
        className,
      )}
      role="status"
      aria-live="polite"
      aria-label="Loading page"
    >
      <div className="flex flex-col items-center gap-4">
        <Spinner size="lg" />
        <p className="text-sm text-darkgrey-500">Loading dashboard…</p>
      </div>
    </div>
  );
}