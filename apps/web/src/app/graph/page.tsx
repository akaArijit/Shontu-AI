import type { Metadata } from "next";
import { Suspense } from "react";
import BenchmarkGraphClient from "@/components/BenchmarkGraphClient";

export const metadata: Metadata = {
  title: "Benchmark Cluster Graph | MFD Portfolio Dashboard",
  description:
    "Zoomable local benchmark cluster graph for mapped folios and benchmark comparisons.",
};

// Force dynamic rendering since this page uses client-side data fetching
export const dynamic = "force-dynamic";

export default function GraphPage() {
  return (
    <Suspense fallback={<div className="panel p-10 text-center text-sm text-parchment-400">Loading...</div>}>
      <BenchmarkGraphClient />
    </Suspense>
  );
}
