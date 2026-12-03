"use client";

import { type ReactNode } from "react";
import { clsx } from "clsx";

type Tone = "success" | "warning" | "danger" | "neutral" | "info" | "default";
type Size = "xs" | "sm" | "md";

const toneStyles: Record<string, string> = {
  success: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  warning: "bg-amber-50 text-amber-700 ring-amber-200",
  danger: "bg-rose-50 text-rose-700 ring-rose-200",
  neutral: "bg-beige-200 text-darkgrey-600 ring-beige-300",
  info: "bg-steelblue-50 text-steelblue-700 ring-steelblue-200",
  default: "bg-beige-200 text-darkgrey-600 ring-beige-300",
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