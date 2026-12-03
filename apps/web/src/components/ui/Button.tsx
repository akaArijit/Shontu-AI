"use client";

import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { clsx } from "clsx";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "tertiary" | "ghost" | "danger" | "ghostDanger";
  size?: "xs" | "sm" | "md" | "lg" | "xl";
  loading?: boolean;
  icon?: ReactNode;
  iconPosition?: "left" | "right";
  fullWidth?: boolean;
}

const variantStyles = {
  primary: "bg-darkgrey-900 text-white hover:bg-darkgrey-800 active:bg-darkgrey-700",
  secondary: "bg-steelblue-400 text-darkgrey-900 hover:bg-steelblue-500 active:bg-steelblue-600",
  tertiary: "bg-transparent text-steelblue-600 hover:text-steelblue-700 hover:bg-steelblue-50",
  ghost: "bg-transparent text-darkgrey-600 hover:text-darkgrey-900 hover:bg-purple-pastel-50",
  danger: "bg-rose-500 text-white hover:bg-rose-600 active:bg-rose-700",
  ghostDanger: "text-rose-600 hover:bg-rose-50 active:bg-rose-100",
};

const sizeStylesMap = {
  xs: "px-2.5 py-1 text-[11px]",
  sm: "px-3 py-1.5 text-[12px]",
  md: "px-4 py-2 text-sm",
  lg: "px-6 py-3 text-base",
  xl: "px-8 py-4 text-lg",
};

const baseStyles = "inline-flex items-center justify-center gap-2 font-semibold rounded-lg transition-all duration-150 disabled:cursor-not-allowed disabled:opacity-40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-steelblue-500/50 focus-visible:ring-offset-2 focus-visible:ring-offset-purple-pastel-400";

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      children,
      variant = "primary",
      size = "md",
      loading = false,
      icon,
      iconPosition = "left",
      fullWidth = false,
      className = "",
      disabled,
      ...props
    },
    ref,
  ) => {
    const isDisabled = disabled || loading;

    return (
      <button
        ref={ref}
        className={clsx(
          baseStyles,
          variantStyles[variant],
          sizeStylesMap[size],
          fullWidth && "w-full",
          className,
        )}
        disabled={isDisabled}
        aria-busy={loading}
        {...props}
      >
        {loading ? (
          <svg
            className="h-4 w-4 animate-spin"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        ) : (
          <>
            {icon && iconPosition === "left" && (
              <span aria-hidden="true" className="flex-shrink-0">{icon}</span>
            )}
            <span>{children}</span>
            {icon && iconPosition === "right" && (
              <span aria-hidden="true" className="flex-shrink-0">{icon}</span>
            )}
          </>
        )}
      </button>
    );
  },
);

Button.displayName = "Button";