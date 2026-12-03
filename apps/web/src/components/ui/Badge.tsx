"use client";

import { type ReactNode } from "react";
import { clsx } from "clsx";

type Tone = "success" | "warning" | "danger" | "neutral" | "info" | "default";
type Size = "xs" | "sm" | "md";

const toneStyles: Record<string, string> = {
  success: "bg-emerald-400/10 text-emerald-300 ring-emerald-400/25",
  warning: "bg-amber-400/10 text-amber-300 ring-amber-400/25",
  danger: "bg-rose-400/10 text-rose-300 ring-rose-400/25",
  neutral: "bg-parchment-50/[0.06] text-parchment-300 ring-warm-100/15",
  info: "bg-copper-400/10 text-copper-300 ring-copper-400/25",
  default: "bg-parchment-50/[0.06] text-parchment-300 ring-warm-100/15",
};

const sizeStyles = {
  xs: "px-1.5 py-0.5 text-[10px]",
  sm: "px-2 py-0.5 text-[11px]",
  md: "px-2.5 py-0.5 text-sm",
};

export interface BadgeProps {
  children: React.ReactNode;
  tone?: "success" | "warning" | "danger" | "neutral" | "info" | "default";
  size?: "xs" | "sm" | "md";
  className?: string;
}

export function Badge({
  children,
  tone = "default",
  size = "sm",
  className = "",
}: BadgeProps) {
  const toneClass = toneStyles[tone] || toneStyles.default;
  const sizeClass = sizeStyles[size] || sizeStyles.sm;

  return (
    <span
      className={clsx(
        "inline-flex shrink-0 items-center whitespace-nowrap rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ring-inset",
        toneClass,
        sizeClass,
        className,
      )}
    >
      {children}
    </span>
  );
}