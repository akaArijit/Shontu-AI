"use client";

import {
  Fragment,
  type ReactNode,
  useEffect,
  useRef,
  useCallback,
} from "react";
import { createPortal } from "react-dom";
import { clsx } from "clsx";
import { X } from "lucide-react";

interface DialogProps {
  open: boolean;
  onClose: () => void;
  title?: string;
  description?: string;
  children: React.ReactNode;
  size?: "sm" | "md" | "lg" | "xl" | "full";
  showClose?: boolean;
  closeOnOverlayClick?: boolean;
  closeOnEscape?: boolean;
}

const sizeStyles = {
  sm: "max-w-md",
  md: "max-w-lg",
  lg: "max-w-2xl",
  xl: "max-w-4xl",
  full: "max-w-[90vw]",
};

export function Dialog({
  open,
  onClose,
  title,
  description,
  children,
  size = "md",
  showClose = true,
  closeOnOverlayClick = true,
  closeOnEscape = true,
}: DialogProps) {
  const overlayRef = useRef<HTMLDivElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);
  const previousActiveElement = useRef<HTMLElement | null>(null);

  const handleKeyDown = useCallback(
    (event: KeyboardEvent) => {
      if (event.key === "Escape" && closeOnEscape) {
        onClose();
      }
    },
    [closeOnEscape]
  );

  const handleTabKeyDown = useCallback(
    (e: KeyboardEvent) => {
      if (e.key === "Tab") {
        const focusableElements = contentRef.current?.querySelectorAll(
          'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        );
        const focusableArray = Array.from(focusableElements || []);
        const firstElement = focusableArray[0] as HTMLElement;
        const lastElement = focusableArray[focusableArray.length - 1] as HTMLElement;

        if (e.shiftKey && document.activeElement === firstElement) {
          e.preventDefault();
          lastElement.focus();
        } else if (!e.shiftKey && document.activeElement === lastElement) {
          e.preventDefault();
          firstElement.focus();
        }
      }
    },
    []
  );

  useEffect(() => {
    if (open) {
      previousActiveElement.current = document.activeElement as HTMLElement;
      document.body.style.overflow = "hidden";
      contentRef.current?.focus();

      document.addEventListener("keydown", handleKeyDown);
      document.addEventListener("keydown", handleTabKeyDown);
      return () => {
        document.body.style.overflow = "";
        document.removeEventListener("keydown", handleKeyDown);
        document.removeEventListener("keydown", handleTabKeyDown);
        previousActiveElement.current?.focus();
      };
    }
  }, [open, closeOnEscape]);

  if (!open) return null;

  const overlayClickHandler = (e: React.MouseEvent<HTMLDivElement>) => {
    if (e.target === e.currentTarget && closeOnOverlayClick) {
      onClose();
    }
  };

  const contentKeyDownHandler = (e: React.KeyboardEvent) => {
    if (e.key === "Escape" && closeOnEscape) {
      onClose();
    }
  };

  const portalContent = (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-darkgrey-900/60 backdrop-blur-sm"
      onClick={overlayClickHandler}
      role="presentation"
    >
      <div
        ref={contentRef}
        className={clsx(
          "bg-warmwhite-100 rounded-2xl shadow-modal border border-beige-300/50 w-full max-h-[90vh] overflow-y-auto",
          sizeStyles[size],
        )}
        role="dialog"
        aria-modal="true"
        aria-labelledby={title ? "dialog-title" : undefined}
        aria-describedby={description ? "dialog-description" : undefined}
        tabIndex={-1}
        onKeyDown={contentKeyDownHandler}
      >
        {(title || showClose) && (
          <div className="flex items-start justify-between gap-4 pb-4 border-b border-beige-300/50">
            <div className="min-w-0">
              {title && (
                <h2
                  id="dialog-title"
                  className="text-xl font-semibold tracking-tight text-darkgrey-900"
                >
                  {title}
                </h2>
              )}
              {description && (
                <p className="mt-1 text-sm leading-6 text-darkgrey-500">{description}</p>
              )}
            </div>
            <button
              type="button"
              className="btn-tertiary shrink-0 px-3 py-1.5 text-xs"
              onClick={onClose}
              aria-label="Close dialog"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
        )}
        <div className="mt-4 max-h-[calc(90vh-200px)] overflow-y-auto">
          {children}
        </div>
      </div>
    </div>
  );

  return createPortal(portalContent, document.body);
}

interface ConfirmDialogProps {
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
  confirmText?: string;
  cancelText?: string;
  variant?: "danger" | "primary";
  loading?: boolean;
}

export function ConfirmDialog({
  open,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = "Confirm",
  cancelText = "Cancel",
  variant = "primary",
  loading = false,
}: ConfirmDialogProps) {
  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-darkgrey-900/60 backdrop-blur-sm"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      role="presentation"
    >
      <div
        className="bg-warmwhite-100 rounded-2xl shadow-modal border border-beige-300/50 w-full max-w-md p-6"
        role="dialog"
        aria-modal="true"
        aria-labelledby="confirm-title"
      >
        <div className="flex items-start gap-3">
          <span className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-rose-50 text-sm font-semibold text-rose-600 ring-1 ring-inset ring-rose-200">
            !
          </span>
          <div>
            <h2 className="text-base font-semibold text-darkgrey-900">{title}</h2>
            <p className="mt-2 text-sm leading-6 text-darkgrey-500">{message}</p>
          </div>
        </div>

        <div className="mt-6 flex justify-end gap-2">
          <button
            type="button"
            className="btn-secondary"
            onClick={onClose}
            disabled={loading}
          >
            {cancelText}
          </button>
          <button
            type="button"
            className={clsx(
              variant === "danger" ? "btn-danger" : "btn-primary",
            )}
            disabled={loading}
            onClick={() => {
              onConfirm();
              onClose();
            }}
          >
            {loading ? "Processing…" : confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}