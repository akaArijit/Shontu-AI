"use client";

import { clsx } from "clsx";

interface SkeletonProps {
  className?: string;
  variant?: "text" | "circular" | "rectangular";
  width?: string | number;
  height?: string | number;
  lines?: number;
}

export function Skeleton({
  className = "",
  variant = "text",
  width,
  height,
  lines = 1,
}: SkeletonProps) {
  const baseStyles = "animate-pulse rounded bg-beige-200";

  if (variant === "circular") {
    return (
      <div
        className={clsx(
          "rounded-full",
          "bg-beige-200 animate-pulse",
          "relative overflow-hidden"
        )}
        style={{
          width: width || "1rem",
          height: height || "1rem",
        }}
      />
    );
  }

  if (variant === "rectangular") {
    return (
      <div
        className={clsx(
          "rounded-lg",
          "bg-beige-200 animate-pulse",
        )}
        style={{
          width: width || "100%",
          height: height || "1rem",
        }}
      />
    );
  }

  // Text variant - multiple lines
  return (
    <div className="space-y-2">
      {Array.from({ length: lines }, (_, i) => (
        <div
          key={i}
          className={clsx(
            "rounded",
            "bg-beige-200 animate-pulse",
            i === lines - 1 && width ? "w-3/4" : "w-full",
          )}
          style={{
            height: "1rem",
            width: i === lines - 1 && width ? width : "100%",
          }}
        />
      ))}
    </div>
  );
}

export function SkeletonCard({ className = "", lines = 3 }: { className?: string; lines?: number }) {
  return (
    <div className="rounded-2xl border border-beige-300 bg-beige-50 shadow-card p-4 space-y-4 animate-pulse">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 rounded-full bg-beige-200 animate-pulse" />
        <div className="flex-1 space-y-2">
          <div className="h-4 w-3/4 rounded bg-beige-200 animate-pulse" />
          <div className="h-3 w-1/4 rounded bg-beige-200 animate-pulse" />
        </div>
      </div>
      <div className="space-y-2">
        {Array.from({ length: 3 }, (_, i) => (
          <div key={i} className="h-4 w-full rounded bg-beige-200 animate-pulse" />
        ))}
      </div>
    </div>
  );
}

export function SkeletonTable({ rows = 5, columns = 6 }: { rows?: number; columns?: number }) {
  return (
    <div className="overflow-x-auto animate-pulse">
      <table className="w-full min-w-[3100px] border-collapse text-left text-sm">
        <thead className="border-y border-beige-300 bg-purple-pastel-400/35 text-[11px] uppercase tracking-[0.14em] text-darkgrey-900 font-semibold">
          <tr>
            {Array.from({ length: 15 }, (_, i) => (
              <th key={i} className="px-4 py-3 font-semibold">
                <div className="h-4 w-24 rounded bg-beige-200 animate-pulse" />
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-beige-200 text-darkgrey-700">
          {Array.from({ length: 5 }, (_, row) => (
            <tr key={row} className="align-top transition-colors duration-150 hover:bg-purple-pastel-50">
              {Array.from({ length: 15 }, (_, col) => (
                <td key={col} className="px-4 py-4">
                  <div className="h-4 w-24 rounded bg-beige-200 animate-pulse" />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}