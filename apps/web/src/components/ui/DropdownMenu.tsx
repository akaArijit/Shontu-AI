"use client";

import { useState, useRef, useEffect, type ReactNode, isValidElement } from "react";
import { createPortal } from "react-dom";
import { clsx } from "clsx";
import { ChevronDown } from "lucide-react";

interface DropdownMenuProps {
  trigger: React.ReactElement;
  children: React.ReactNode;
  align?: "start" | "end";
  offset?: number;
}

export function DropdownMenu({
  trigger: triggerElement,
  children,
  align = "start",
  offset = 4,
}: DropdownMenuProps) {
  const [open, setOpen] = useState(false);
  const triggerRef = useRef<HTMLDivElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        contentRef.current &&
        !contentRef.current.contains(event.target as Node) &&
        triggerRef.current &&
        !triggerRef.current.contains(event.target as Node)
      ) {
        setOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleTriggerClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    setOpen(!open);
  };

  return (
    <>
      <div
        ref={triggerRef}
        onClick={handleTriggerClick}
        className="inline-flex"
      >
        {triggerElement}
      </div>
      {open && createPortal(
        <div
          className="fixed inset-0 z-50"
          onClick={() => setOpen(false)}
        >
          <div
            ref={contentRef}
            className={clsx(
              "rounded-xl border border-beige-300 bg-warmwhite-100 shadow-card",
              "min-w-[180px] max-w-[280px] py-1.5",
              "shadow-lg",
              "animate-slide-up",
            )}
            role="menu"
            aria-orientation="vertical"
          >
            {children}
          </div>
        </div>
      , document.body)}
    </>
  );
}

interface DropdownMenuItemProps {
  children: React.ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  icon?: React.ReactNode;
  shortcut?: string;
  destructive?: boolean;
}

export function DropdownMenuItem({
  children,
  onClick,
  disabled = false,
  icon,
  shortcut,
  destructive = false,
}: DropdownMenuItemProps) {
  return (
    <button
      type="button"
      role="menuitem"
      disabled={disabled}
      onClick={() => !disabled && onClick?.()}
      className={clsx(
        "w-full flex items-center gap-2 px-3 py-2 text-sm font-medium transition-colors",
        "text-darkgrey-900 hover:bg-purple-pastel-50 hover:text-darkgrey-900",
        "disabled:opacity-40 disabled:cursor-not-allowed",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-steelblue-500/50",
        destructive && "text-rose-600 hover:bg-rose-50",
      )}
    >
      {icon && <span className="flex h-4 w-4 shrink-0">{icon}</span>}
      <span className="flex-1 truncate">{children}</span>
      {shortcut && (
        <span className="ml-auto text-[10px] font-medium text-darkgrey-400">{shortcut}</span>
      )}
    </button>
  );
}

export function DropdownMenuSeparator() {
  return <hr className="border-beige-300/50 my-1" role="separator" />;
}

export function DropdownMenuLabel({ children }: { children: React.ReactNode }) {
  return (
    <div className="px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.1em] text-darkgrey-500">
      {children}
    </div>
  );
}

export function DropdownMenuShortcut({ children }: { children: React.ReactNode }) {
  return (
    <span className="ml-auto text-[10px] font-medium text-darkgrey-400">
      {children}
    </span>
  );
}