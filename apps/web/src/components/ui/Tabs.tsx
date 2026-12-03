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
          variant === "pills" && "bg-beige-200 rounded-xl p-1",
          variant === "underline" && "border-b border-beige-300",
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
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-steelblue-500/50 focus-visible:ring-offset-2 focus-visible:ring-offset-purple-pastel-400",
              "disabled:opacity-40 disabled:cursor-not-allowed",
              tab.disabled
                ? "text-darkgrey-400 cursor-not-allowed"
                : activeTab === tab.value
                ? variant === "pills"
                  ? "bg-purple-pastel-400 text-darkgrey-900"
                  : variant === "underline"
                  ? "text-steelblue-600 border-b-2 border-steelblue-500"
                  : "text-steelblue-600"
                : "text-darkgrey-600 hover:text-darkgrey-900",
              variant === "pills" &&
                "rounded-lg px-3 py-1.5 hover:bg-purple-pastel-100",
              variant === "underline" &&
                "pb-3 border-b-2 border-transparent hover:border-steelblue-400/40",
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