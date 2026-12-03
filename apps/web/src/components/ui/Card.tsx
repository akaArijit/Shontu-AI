"use client";

import { type ReactNode } from "react";
import { clsx } from "clsx";

interface CardProps {
  children: ReactNode;
  className?: string;
  variant?: "default" | "muted" | "inset" | "glass";
  padding?: "none" | "sm" | "md" | "lg";
  hover?: boolean;
  onClick?: () => void;
}

const paddingStyles = {
  none: "",
  sm: "p-3",
  md: "p-4",
  lg: "p-6",
};

const variantStyles = {
  default: "rounded-2xl border border-warm-100/10 bg-ink-800/95 shadow-card transition-colors",
  muted: "rounded-xl border border-warm-100/10 bg-parchment-50/[0.035]",
  inset: "rounded-xl border border-warm-100/10 bg-ink-850/80",
  glass: "rounded-2xl border border-warm-100/15 bg-ink-800/70 shadow-card backdrop-blur-sm",
};

const hoverStyles = "hover:border-copper-400/20 hover:bg-ink-800/98 transition-colors duration-150";

export function Card({
  children,
  className = "",
  variant = "default",
  padding = "md",
  hover = false,
  onClick,
}: CardProps) {
  return (
    <div
      className={clsx(
        "rounded-2xl transition-colors duration-150",
        "border border-warm-100/10",
        "bg-ink-800/95",
        "shadow-card",
        "transition-colors duration-150",
        hover && "hover:border-copper-400/20 hover:bg-ink-800/98 transition-colors duration-150",
        onClick && "cursor-pointer",
        className,
      )}
      onClick={onClick}
    >
      <div className="p-4">{children}</div>
    </div>
  );
}

export const CardHeader = ({
  children,
  className = "",
}: { children: React.ReactNode; className?: string }) => (
  <div className="px-4 pt-4 pb-2">{children}</div>
);

export const CardTitle = ({
  children,
  className = "",
}: { children: React.ReactNode; className?: string }) => (
  <h3 className="text-lg font-semibold text-parchment-100">{children}</h3>
);

export const CardDescription = ({
  children,
  className = "",
}: { children: React.ReactNode; className?: string }) => (
  <p className="mt-1 text-sm text-parchment-400">{children}</p>
);

export const CardContent = ({
  children,
  className = "",
}: { children: React.ReactNode; className?: string }) => (
  <div className="px-4 pb-4">{children}</div>
);

export const CardFooter = ({
  children,
  className = "",
}: { children: React.ReactNode; className?: string }) => (
  <div className="px-4 pb-4 pt-2 border-t border-warm-100/10">{children}</div>
);