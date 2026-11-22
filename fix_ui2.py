with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'r') as f:
    content = f.read()

# Find the section and replace it
start_marker = '<section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">'
end_marker = '            </div>'

start_idx = content.find(start_marker)
if start_idx == -1:
    print('Start marker not found')
    exit(1)

# Find the end of the div (the one that closes the grid)
div_start = content.find('<div className="mb-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3 xl:grid-cols-6">', start_idx)
if div_start == -1:
    print('Div start not found')
    exit(1)

# Find the matching closing div
brace_count = 0
end_idx = -1
for i in range(div_start, len(content)):
    if content[i] == '<' and content[i+1:i+4] == 'div':
        brace_count += 1
    elif content[i:i+6] == '</div>':
        brace_count -= 1
        if brace_count == 0:
            end_idx = i + 6
            break

if end_idx == -1:
    print('End div not found')
    exit(1)

old = content[start_idx:end_idx]
print('Found section length:', len(old))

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

if content[start_idx:end_idx] == old:
    content = content[:start_idx] + new + content[end_idx:]
    with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'w') as f:
        f.write(content)
    print('Fixed')
else:
    print('Content mismatch')
    print('Expected start:', repr(old[:100]))
    print('Actual start:', repr(content[start_idx:start_idx+100]))