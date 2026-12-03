"use client";

import { useState, type ReactNode, Children, isValidElement } from "react";
import { clsx } from "clsx";
import { ChevronDown } from "lucide-react";

interface AccordionItemProps {
  value: string;
  title: string;
  children: React.ReactNode;
  disabled?: boolean;
  className?: string;
  open?: boolean;
  onToggle?: () => void;
}

function AccordionItem({
  value,
  title,
  children,
  disabled = false,
  className = "",
  open = false,
  onToggle,
}: AccordionItemProps) {
  const [internalOpen, setInternalOpen] = useState(false);
  const isControlled = open !== undefined;

  const handleToggle = () => {
    if (!disabled) {
      if (isControlled) {
        onToggle?.();
      } else {
        setInternalOpen(!internalOpen);
      }
    }
  };

  const isOpen = isControlled ? open : internalOpen;

  return (
    <div className={clsx("border border-warm-100/10 rounded-xl overflow-hidden", "bg-ink-800/95")}>
      <button
        type="button"
        className={clsx(
          "w-full flex items-center justify-between gap-3 px-4 py-3.5",
          "text-left text-parchment-100 font-medium",
          "hover:bg-copper-400/[0.02]",
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-copper-400/50 focus-visible:ring-offset-2 focus-visible:ring-offset-ink-950",
          "disabled:opacity-40 disabled:cursor-not-allowed",
          "transition-colors duration-150",
        )}
        onClick={handleToggle}
        disabled={disabled}
        aria-expanded={isOpen}
        aria-controls={`accordion-content-${value}`}
      >
        <span className="flex-1">{title}</span>
        <ChevronDown
          className={clsx(
            "h-5 w-5 flex-shrink-0 transition-transform duration-200",
            "text-parchment-400",
            isOpen && "rotate-180",
          )}
          aria-hidden="true"
        />
      </button>
      <div
        id={`accordion-content-${value}`}
        className={clsx(
          "overflow-hidden transition-all duration-200 ease-in-out",
          "border-t border-warm-100/10",
          isOpen ? "max-h-96 opacity-100" : "max-h-0 opacity-0",
        )}
        style={{ maxHeight: isOpen ? "9999px" : "0", overflow: "hidden" }}
      >
        <div className="px-4 pb-4 pt-2 text-parchment-300">{children}</div>
      </div>
    </div>
  );
}

interface AccordionProps {
  children: React.ReactNode;
  value?: string | string[];
  multiple?: boolean;
  onChange?: (value: string | string[]) => void;
  className?: string;
  type?: "single" | "multiple";
}

export function Accordion({
  children,
  value,
  multiple = false,
  onChange,
  className = "",
}: AccordionProps) {
  const [openValues, setOpenValues] = useState<string[]>(() => {
    if (value === undefined) return [];
    return Array.isArray(value) ? value : [value];
  });

  const handleToggle = (itemValue: string) => {
    setOpenValues((prev) => {
      const newValues = multiple
        ? prev.includes(itemValue)
          ? prev.filter((v) => v !== itemValue)
          : [...prev, itemValue]
        : prev.includes(itemValue)
          ? []
          : [itemValue];

      onChange?.(multiple ? newValues : newValues[0]);
      return newValues;
    });
  };

  return (
    <div className={clsx("space-y-2", className)}>
      {Children.map(children, (child) => {
        if (!isValidElement(child)) return null;

        const { value: childValue, title, children: childChildren, disabled } = child.props as AccordionItemProps;
        const isOpen = openValues.includes(childValue);

        return (
          <AccordionItem
            key={childValue}
            value={childValue}
            title={title}
            children={childChildren}
            disabled={disabled}
            open={isOpen}
            onToggle={() => handleToggle(childValue)}
          />
        );
      })}
    </div>
  );
}

export { AccordionItem };