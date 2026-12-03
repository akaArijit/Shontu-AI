"use client";

import { useState, type ReactNode } from "react";
import { clsx } from "clsx";

interface TabItem {
  value: string;
  label: string;
  disabled?: boolean;
  icon?: React.ReactNode;
}

interface TabsProps {
  tabs: TabItem[];
  activeTab: string;
  onChange: (value: string) => void;
  className?: string;
  variant?: "default" | "pills" | "underline";
  fullWidth?: boolean;
}

export function Tabs({
  tabs,
  activeTab,
  onChange,
  className = "",
  variant = "default",
  fullWidth = false,
}: TabsProps) {
  return (
    <div className={clsx("w-full", className)}>
      <div
        className={clsx(
          "flex gap-1",
          variant === "pills" && "bg-parchment-50/[0.03] rounded-xl p-1",
          variant === "underline" && "border-b border-warm-100/15",
          fullWidth && "w-full",
        )}
        role="tablist"
        aria-label="Tabs"
      >
        {tabs.map((tab) => (
          <button
            key={tab.value}
            role="tab"
            aria-selected={activeTab === tab.value}
            aria-disabled={tab.disabled}
            onClick={() => !tab.disabled && onChange(tab.value)}
            className={clsx(
              "relative px-4 py-2 text-sm font-medium transition-colors duration-150",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-copper-400/50 focus-visible:ring-offset-2 focus-visible:ring-offset-ink-950",
              "disabled:opacity-40 disabled:cursor-not-allowed",
              tab.disabled
                ? "text-parchment-400 cursor-not-allowed"
                : activeTab === tab.value
                ? variant === "pills"
                  ? "bg-copper-400/10 text-copper-300"
                  : variant === "underline"
                  ? "text-copper-300 border-b-2 border-copper-400"
                  : "text-copper-300"
                : "text-parchment-400 hover:text-parchment-200",
              variant === "pills" &&
                "rounded-lg px-3 py-1.5 hover:bg-parchment-50/[0.045]",
              variant === "underline" &&
                "pb-3 border-b-2 border-transparent hover:border-copper-400/40",
            )}
            disabled={tab.disabled}
          >
            {tab.icon && <span className="mr-2 flex-shrink-0">{tab.icon}</span>}
            {tab.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export function TabPanel({
  children,
  value,
  activeValue,
  className = "",
}: {
  children: React.ReactNode;
  value: string;
  activeValue: string;
  className?: string;
}) {
  if (value !== activeValue) return null;
  return <div className={clsx("mt-4", className)}>{children}</div>;
}