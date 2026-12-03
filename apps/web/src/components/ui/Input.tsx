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
            className="block text-sm font-medium text-darkgrey-600 mb-1.5"
          >
            {label}
            {required && (
              <span className="text-rose-500 ml-1" aria-hidden="true">
                *
              </span>
            )}
          </label>
        )}
        <div className="relative">
          { /* Leading icon */ }
          {leadingIcon && (
            <div
              className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none text-darkgrey-400"
              aria-hidden="true"
            >
              {leadingIcon}
            </div>
          )}
          <input
            ref={ref}
            id={inputId}
            className={clsx(
              "w-full rounded-lg border bg-white px-3 py-2.5 text-sm font-medium text-darkgrey-900",
              "transition-colors duration-150",
              "placeholder:text-darkgrey-400",
              "disabled:opacity-40 disabled:cursor-not-allowed",
              // Default state
              "border-beige-300 bg-white",
              // Hover
              "hover:border-beige-400",
              // Focus
              "focus:border-steelblue-500 focus:ring-2 focus:ring-steelblue-500/20 focus:outline-none",
              // Error state
              error && "border-rose-400 focus:border-rose-400 focus:ring-2 focus:ring-rose-400/20",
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
              className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-darkgrey-400"
              aria-hidden="true"
            >
              {trailingIcon}
            </div>
          )}
          { /* Error icon */ }
          {error && (
            <div
              className="absolute inset-y-0 right-0 flex items-center pr-3 text-rose-500"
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
            className="mt-1.5 text-xs text-rose-600 flex items-center gap-1"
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
          <p id={hintId} className="mt-1.5 text-xs text-darkgrey-400">
            {hint}
          </p>
        )}
      </div>
    );
  },
);

Input.displayName = "Input";