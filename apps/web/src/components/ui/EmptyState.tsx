"use client";

import { type ReactNode } from "react";
import { clsx } from "clsx";

interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description?: string;
  action?: {
    label: string;
    onClick: () => void;
    variant?: "primary" | "secondary";
  };
  className?: string;
}

export function EmptyState({
  icon,
  title,
  description,
  action,
  className = "",
}: EmptyStateProps) {
  return (
    <div
      className={clsx(
        "flex flex-col items-center justify-center text-center py-12 px-4",
        className,
      )}
    >
      {icon && (
        <div className="flex h-14 w-14 items-center justify-center rounded-full bg-steelblue-50 text-xl text-steelblue-600 ring-1 ring-inset ring-steelblue-200 mb-4">
          {icon}
        </div>
      )}
      <h3 className="text-base font-semibold text-darkgrey-900">{title}</h3>
      {description && (
        <p className="mt-2 max-w-md text-sm leading-6 text-darkgrey-500">
          {description}
        </p>
      )}
      {action && (
        <button
          type="button"
          className={clsx(
            "mt-4 rounded-lg px-4 py-2 text-sm font-semibold transition-all duration-150",
            action.variant === "primary"
              ? "btn-primary"
              : "btn-secondary",
          )}
          onClick={action.onClick}
        >
          {action.label}
        </button>
      )}
    </div>
  );
}

export function EmptyStateCard({
  icon,
  title,
  description,
  action,
  className = "",
}: EmptyStateProps) {
  return (
    <div className="panel flex flex-col items-center justify-center text-center p-8">
      <EmptyState icon={icon} title={title} description={description} action={action} />
    </div>
  );
}