"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/LoadingState";

function stageFor(kind: "preview" | "confirm" | "demo", seconds: number) {
  if (kind === "preview") {
    if (seconds < 2) return "Uploading files to local temporary storage";
    if (seconds < 6) return "Reading rows and checking headers, dates and amounts";
    if (seconds < 12) {
      return "Matching clients, folios, transactions and benchmark mappings";
    }
    return "Finishing the preview. Large files can take a little longer.";
  }
  if (kind === "confirm") {
    if (seconds < 3) return "Saving normalized rows and preserving reviewed mappings";
    if (seconds < 8) return "Reconciling folios, clients and transactions";
    return "Rebuilding graph and dashboard indexes";
  }
  return "Generating and loading the local demo snapshot";
}

export default function ImportProgress({
  kind,
}: {
  kind: "preview" | "confirm" | "demo";
}) {
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    const started = Date.now();
    const timer = window.setInterval(() => {
      setSeconds(Math.floor((Date.now() - started) / 1000));
    }, 500);
    return () => window.clearInterval(timer);
  }, []);

  const stage = stageFor(kind, seconds);

  return (
    <Card className="border-copper-400/30 bg-copper-400/[0.04]">
      <CardHeader className="px-4 py-3">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <Badge tone="info" size="sm" className="mb-2">
              {kind === "confirm"
                ? "Saving snapshot"
                : kind === "demo"
                  ? "Loading demo"
                  : "Preparing preview"}
            </Badge>
            <CardTitle className="text-base">{stageFor(kind, seconds)}</CardTitle>
            <p className="mt-1 max-w-3xl text-sm text-parchment-400">
              The page stays responsive while the server processes the files. Raw
              uploads are held only in temporary local storage and are deleted
              when this operation finishes.
            </p>
          </div>
          <Badge tone="neutral" size="sm">
            {seconds}s
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="px-4 pb-4">
        <div
          className="h-2 overflow-hidden rounded-full bg-parchment-50/[0.07]"
          role="progressbar"
          aria-label={stageFor(kind, seconds)}
        >
          <div className="h-full w-2/3 animate-pulse rounded-full bg-copper-400/80" />
        </div>
        <p className="mt-3 text-xs text-parchment-500">
          Preview does not change the current snapshot. Nothing is confirmed until
          you review the summary and choose Confirm import.
        </p>
      </CardContent>
    </Card>
  );
}