"use client";

import Link from "next/link";

export default function AppNav({
  active,
}: {
  active: "upload" | "review" | "graph" | "benchmarks";
}) {
  const base = "rounded-lg px-4 py-2 text-sm font-semibold transition-colors duration-150";
  const activeClass = "bg-purple-pastel-400 text-darkgrey-900";
  const idleClass = "text-beige-100 hover:bg-purple-pastel-400/20 hover:text-beige-100";
  
  return (
    <header className="header-nav">
      <div className="max-w-[1400px] mx-auto px-4 md:px-6 lg:px-8 py-3">
        <nav aria-label="Main navigation" className="flex items-center gap-2">
          <Link
            className={`${base} ${active === "upload" ? activeClass : idleClass}`}
            href="/"
          >
            Dashboard
          </Link>
          <Link
            className={`${base} ${active === "graph" ? activeClass : idleClass}`}
            href="/graph"
          >
            Graph
          </Link>
          <Link
            className={`${base} ${active === "benchmarks" ? activeClass : idleClass}`}
            href="/benchmarks"
          >
            Benchmarks
          </Link>
          <Link
            className={`${base} ${active === "review" ? activeClass : idleClass}`}
            href="/business-review"
          >
            Business Review
          </Link>
        </nav>
      </div>
    </header>
  );
}