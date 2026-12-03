"use client";

import { forwardRef, type InputHTMLAttributes } from "react";
import { clsx } from "clsx";

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  hint?: string;
  error?: string;
  leadingIcon?: React.ReactNode;
  trailingIcon?: React.ReactNode;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  (
    {
      label,
      hint,
      error,
      leadingIcon,
      trailingIcon,
      className = "",
      disabled,
      required,
      id,
      ...props
    },
    ref,
  ) => {
    const inputId = id || `input-${Math.random().toString(36).slice(2, 9)}`;
    const hintId = `${inputId}-hint`;
    const errorId = `${inputId}-error`;

    return (
      <div className="w-full">
        {label && (
          <label
            htmlFor={inputId}
            className="block text-sm font-medium text-parchment-200 mb-1.5"
          >
            {label}
            {required && (
              <span className="text-rose-400 ml-1" aria-hidden="true">
                *
              </span>
            )}
          </label>
        )}
        <div className="relative">
          { /* Leading icon */ }
          {leadingIcon && (
            <div
              className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none text-parchment-400"
              aria-hidden="true"
            >
              {leadingIcon}
            </div>
          )}
          <input
            ref={ref}
            id={inputId}
            className={clsx(
              "w-full rounded-lg border bg-ink-900 text-parchment-100",
              "transition-colors duration-150",
              "placeholder:text-parchment-500",
              "disabled:opacity-40 disabled:cursor-not-allowed",
              "text-parchment-100",
              // Default state
              "border-warm-100/15 bg-ink-900",
              // Hover
              "hover:border-warm-100/25",
              // Focus
              "focus:border-copper-400/55 focus:ring-2 focus:ring-copper-400/15 focus:outline-none",
              // Error state
              error && "border-rose-400/50 focus:border-rose-400 focus:ring-rose-400/15",
              // Padding adjustments for icons
              leadingIcon ? "pl-10" : "px-3",
              trailingIcon ? "pr-10" : "pr-3",
              "py-2.5",
              "text-sm",
              "font-medium",
              "tabular-nums",
            )}
            disabled={disabled}
            required={required}
            aria-invalid={error ? "true" : "false"}
            aria-describedby={error ? errorId : hint ? hintId : undefined}
            {...props}
          />
          { /* Trailing icon */ }
          {trailingIcon && !error && (
            <div
              className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-parchment-400"
              aria-hidden="true"
            >
              {trailingIcon}
            </div>
          )}
          { /* Error icon */ }
          {error && (
            <div
              className="absolute inset-y-0 right-0 flex items-center pr-3 text-rose-400"
              aria-hidden="true"
            >
              <svg
                className="h-4 w-4"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z"
                />
              </svg>
            </div>
          )}
        </div>
        { /* Error message */ }
        {error && (
          <p
            id={errorId}
            className="mt-1.5 text-xs text-rose-300 flex items-center gap-1"
            role="alert"
          >
            <svg
              className="h-3 w-3 flex-shrink-0"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z"
              />
            </svg>
            {error}
          </p>
        )}
        { /* Hint text */ }
        {hint && !error && (
          <p id={hintId} className="mt-1.5 text-xs text-parchment-400">
            {hint}
          </p>
        )}
      </div>
    );
  },
);

Input.displayName = "Input";