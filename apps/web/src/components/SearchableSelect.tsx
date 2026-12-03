"use client";

import { useMemo, useState } from "react";
import { Badge } from "@/components/ui/Badge";
import { Card, CardContent } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Tooltip } from "@/components/ui/Tooltip";

export function SearchableSelect({
  label,
  options,
  value,
  onChange,
  placeholder = "Choose…",
}: {
  label?: string;
  options: string[];
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
}) {
  const [open, setOpen] = useState(false);
  const [filter, setFilter] = useState("");
  const [highlighted, setHighlighted] = useState(-1);
  const filtered = useMemo(
    () => options.filter((o) => o.toLowerCase().includes(filter.toLowerCase())),
    [options, filter]
  );

  const exactMatch = (v: string) =>
    options.find((opt) => opt.toLowerCase() === v.toLowerCase());

  const selectOption = (opt: string) => {
    onChange(opt);
    setFilter(opt);
    setOpen(false);
    setHighlighted(-1);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!open || !filter) return;
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setHighlighted((prev) => Math.min(prev + 1, filtered.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setHighlighted((prev) => Math.max(prev - 1, -1));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (highlighted >= 0 && filtered[highlighted]) {
        selectOption(filtered[highlighted]);
      } else if (exactMatch(filter)) {
        selectOption(exactMatch(filter)!);
      }
    } else if (e.key === "Escape") {
      setOpen(false);
      setHighlighted(-1);
    }
  };

  const handleBlur = () => {
    setTimeout(() => setOpen(false), 120);
  };

  const handleListMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
  };

  return (
    <label className="block">
      {label && <span className="eyebrow">{label}</span>}
      <div className="relative mt-2">
        <Input
          type="text"
          placeholder={placeholder}
          value={value || filter}
          onChange={(e) => {
            const v = e.target.value;
            setFilter(v);
            setHighlighted(-1);
            onChange(v);
            const match = exactMatch(v);
            if (match) onChange(match);
          }}
          onKeyDown={handleKeyDown}
          onFocus={() => setOpen(true)}
          onBlur={handleBlur}
          autoComplete="off"
        />
        {open && filter && (
          <Card className="absolute z-10 w-full mt-1 max-h-60 overflow-auto shadow-lg">
            <CardContent className="p-1">
              {filtered.length === 0 ? (
                <div className="px-3 py-2 text-[11px] text-darkgrey-400">No matches found</div>
              ) : (
                filtered.map((opt, idx) => (
                  <div
                    key={opt}
                    role="option"
                    className={`px-3 py-2 text-sm cursor-pointer ${
                      idx === highlighted
                        ? "bg-purple-pastel-100 text-darkgrey-900"
                        : opt === value
                        ? "bg-purple-pastel-50 text-darkgrey-900"
                        : "text-darkgrey-700 hover:bg-purple-pastel-50"
                    }`}
                    onClick={() => selectOption(opt)}
                  >
                    {opt}
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        )}
      </div>
    </label>
  );
}