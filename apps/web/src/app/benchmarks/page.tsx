import type { Metadata } from "next";
import { Suspense } from "react";
import BenchmarkClient from "@/components/BenchmarkClient";

export const metadata: Metadata = {
  title: "Benchmark Mapping & Data | MFD Portfolio Dashboard",
  description:
    "Local benchmark mapping review and closing-level import for the MFD dashboard.",
};

export const dynamic = "force-dynamic";

export default function BenchmarksPage() {
  return (
    <Suspense fallback={<div className="panel p-10 text-center text-sm text-parchment-400">Loading...</div>}>
      <BenchmarkClient />
    </Suspense>
  );
}
