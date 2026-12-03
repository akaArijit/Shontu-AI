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
  default: "rounded-2xl border border-beige-300 bg-beige-50 shadow-card",
  muted: "rounded-xl border border-beige-300 bg-beige-100",
  inset: "rounded-xl border border-beige-300 bg-beige-100/80",
  glass: "rounded-2xl border border-beige-300/50 bg-beige-50/70 shadow-card backdrop-blur-sm",
};

const hoverStyles = "hover:border-purple-pastel-300 hover:bg-beige-100 transition-colors duration-150";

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
  <div className="px-4 pb-4 pt-2 border-t border-beige-300">{children}</div>
);