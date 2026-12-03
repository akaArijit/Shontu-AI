"use client";

import { type ReactNode } from "react";
import { clsx } from "clsx";

interface CardProps {
  children: ReactNode;
  className?: string;
  variant?: "default" | "muted" | "inset" | "glass" | "container";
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
  default: "rounded-xl border border-beige-300/50 bg-warmwhite-100 shadow-card",
  muted: "rounded-xl border border-beige-300/30 bg-beige-100/50",
  inset: "rounded-xl border border-beige-300/30 bg-beige-100/80",
  glass: "rounded-xl border border-beige-300/50 bg-warmwhite-100/70 shadow-card backdrop-blur-sm",
  container: "rounded-2xl bg-beige-100 shadow-card",
};

const hoverStyles = "hover:border-beige-300 hover:shadow-elevated transition-all duration-150";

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
        variantStyles[variant],
        paddingStyles[padding],
        hover && hoverStyles,
        onClick && "cursor-pointer",
        className,
      )}
      onClick={onClick}
    >
      {children}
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
  <h3 className="text-lg font-semibold text-darkgrey-900">{children}</h3>
);

export const CardDescription = ({
  children,
  className = "",
}: { children: React.ReactNode; className?: string }) => (
  <p className="mt-1 text-sm text-darkgrey-500">{children}</p>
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
  <div className="px-4 pb-4 pt-2 border-t border-beige-300/50">{children}</div>
);