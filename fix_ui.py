with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'r') as f:
    content = f.read()

old = '''        <>
          <section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">
            <div className="mb-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3 xl:grid-cols-6">
            <SummaryCard
              label="Benchmarks"
              value={data?.summary.benchmarks ?? 0}
              note="Nuclei in the graph"
              onClick={() => {
                // Focus on first cluster with folios
                const firstCluster = clusters.find(c => c.stats.folio_count > 0);
                if (firstCluster) {
                  graphRef.current?.focusCluster(firstCluster.id);
                }
              }}
            />
            <SummaryCard
              label="Folios"
              value={data?.summary.folios ?? 0}
              note={`${visibleFolioCount.toLocaleString("en-IN")} shown by filters`}
              onClick={() => {
                // Focus on all visible folios
                graphRef.current?.fitToScreen();
              }}
            />
            <SummaryCard
              label={aheadLabel}
              value={realAheadCount}
              note="Green nodes (real comparisons)"
              tone="text-emerald-300"
              onClick={handleAheadClick}
              active={performanceFilter === "ahead"}
            />
            <SummaryCard
              label={behindLabel}
              value={realBehindCount}
              note="Red nodes (real comparisons)"
              tone="text-rose-300"
              onClick={handleBehindClick}
              active={performanceFilter === "behind"}
            />
            <SummaryCard
              label="In line"
              value={data?.summary.in_line ?? 0}
              note="Real comparisons in line"
              tone="text-parchment-300"
            />
            <SummaryCard
              label="Real comparisons"
              value={realComparisonCount}
              note="Ahead + Behind + In line"
              tone="text-emerald-300"
            />
            <SummaryCard
              label="Benchmark ref (holding)"
              value={data?.summary.benchmark_reference_holding_period ?? 0}
              note="Holding-period references"
              tone="text-sky-300"
            />
            <SummaryCard
              label="Benchmark ref (5y avg)"
              value={data?.summary.benchmark_reference_5y_average ?? 0}
              note="5-year average references"
              tone="text-sky-300"
            />
            <SummaryCard
              label={notAvailableLabel}
              value={notAvailableCount}
              note="Grey comparison gaps"
              tone="text-parchment-300"
              onClick={handleNotAvailableClick}
              active={performanceFilter === "not_available"}
            />
            <SummaryCard
              label={needsReviewLabel}
              value={needsReviewCount}
              note="Amber mapping or data"
              tone="text-amber-300"
              onClick={handleNeedsReviewClick}
              active={performanceFilter === "needs_review"}
            />
            </div>'''

new = '''        <>
          <section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">
            <div className="mb-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3 xl:grid-cols-5">
            <SummaryCard
              label="Benchmarks"
              value={data?.summary.benchmarks ?? 0}
              note="Nuclei in the graph"
              onClick={() => {
                // Focus on first cluster with folios
                const firstCluster = clusters.find(c => c.stats.folio_count > 0);
                if (firstCluster) {
                  graphRef.current?.focusCluster(firstCluster.id);
                }
              }}
            />
            <SummaryCard
              label="Folios"
              value={data?.summary.folios ?? 0}
              note={`${visibleFolioCount.toLocaleString("en-IN")} shown by filters`}
              onClick={() => {
                // Focus on all visible folios
                graphRef.current?.fitToScreen();
              }}
            />
            <SummaryCard
              label={aheadLabel}
              value={realAheadCount}
              note="Green nodes (real comparisons)"
              tone="text-emerald-300"
              onClick={handleAheadClick}
              active={performanceFilter === "ahead"}
            />
            <SummaryCard
              label={behindLabel}
              value={realBehindCount}
              note="Red nodes (real comparisons)"
              tone="text-rose-300"
              onClick={handleBehindClick}
              active={performanceFilter === "behind"}
            />
            <SummaryCard
              label="Real comparisons"
              value={realComparisonCount}
              note="Ahead + Behind"
              tone="text-emerald-300"
            />
            <SummaryCard
              label={notAvailableLabel}
              value={notAvailableCount}
              note="Grey comparison gaps"
              tone="text-parchment-300"
              onClick={handleNotAvailableClick}
              active={performanceFilter === "not_available"}
            />
            <SummaryCard
              label={needsReviewLabel}
              value={needsReviewCount}
              note="Amber mapping or data"
              tone="text-amber-300"
              onClick={handleNeedsReviewClick}
              active={performanceFilter === "needs_review"}
            />
            </div>'''

if old in content:
    content = content.replace(old, new)
    with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'w') as f:
        f.write(content)
    print('Fixed')
else:
    print('Old string not found')
    # Find the section
    idx = content.find('<section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">')
    if idx >= 0:
        print('Found at:', idx)
        print(content[idx:idx+500])