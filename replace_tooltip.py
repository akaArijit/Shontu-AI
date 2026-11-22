with open('apps/web/src/components/BenchmarkGraph.tsx', 'r') as f:
    content = f.read()

# Find the FolioTooltipContent function
start = content.find('function FolioTooltipContent({ folio }: { folio: BenchmarkGraphFolio }) {')
if start == -1:
    print("Function not found!")
    exit(1)

# Find the end of the function (next function definition)
end = content.find('\nfunction ', start + 1)
if end == -1:
    end = len(content)

old_function = content[start:end]
print("OLD FUNCTION LENGTH:", len(old_function))
print("OLD FUNCTION:")
print(old_function)

# Write the new function
new_function = '''function FolioTooltipContent({ folio }: { folio: BenchmarkGraphFolio }) {
  const hasTri = folio.benchmark_tri_return !== undefined && folio.benchmark_tri_return !== null;
  const benchmarkLabel = hasTri ? "Benchmark TRI" : "Benchmark XIRR";
  const differenceClass =
    folio.benchmark_tri_difference === null
      ? "text-parchment-400"
      : folio.benchmark_tri_difference > 0
      ? "text-emerald-300"
      : folio.benchmark_tri_difference < 0
        ? "text-rose-300"
        : "text-parchment-300";
  const benchmarkReturnValue = hasTri ? folio.benchmark_tri_return : folio.benchmark_return;
  const diffValue = hasTri ? folio.benchmark_tri_difference : folio.benchmark_difference;

  const isAvailable = folio.performance === "ahead" || folio.performance === "behind" || folio.performance === "in_line";
  const isXirrNotAvailable = folio.xirr === null && folio.benchmark_comparison_status !== "available";
  
  // Calculate absolute gain/loss
  const absoluteGainLoss = folio.aum !== null && folio.gross_invested !== null
    ? folio.aum - folio.gross_invested
    : null;

  return (
    <div>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="truncate text-[13px] font-semibold text-parchment-50">
            {folio.client_name}
          </p>
          <p className="mt-0.5 font-mono text-[10px] text-copper-300">
            {folio.folio_number}
          </p>
        </div>
        <StatusPill performance={folio.performance} />
      </div>
      <p className="mt-2 text-[11px] font-medium leading-4 text-parchment-200">
        {folio.scheme_name}
      </p>
      <p className="mt-1 text-[10px] text-parchment-400">
        vs <span className="text-parchment-300">{folio.benchmark_name}</span>
      </p>

      <div className="mt-2.5 space-y-1 border-t border-warm-100/15 pt-2.5 text-[10.5px]">
        <TooltipRow
          label="Current value"
          value={folio.aum === null ? "Not available" : formatCurrency(folio.aum)}
          valueClass={folio.aum === null ? "text-parchment-400" : "text-parchment-100"}
        />
        <TooltipRow
          label="Invested amount"
          value={folio.gross_invested === null ? "Not available" : formatCurrency(folio.gross_invested)}
          valueClass={folio.gross_invested === null ? "text-parchment-400" : "text-parchment-100"}
        />
        {absoluteGainLoss !== null && (
          <TooltipRow
            label="Absolute gain/loss"
            value={formatCurrency(absoluteGainLoss)}
            valueClass={absoluteGainLoss >= 0 ? "text-emerald-300" : "text-rose-300"}
          />
        )}
        {folio.holding_period !== null && (
          <TooltipRow
            label="Holding period"
            value={`${folio.holding_period} day${folio.holding_period === 1 ? "" : "s"}`}
          />
        )}
        <TooltipRow
          label="Absolute return"
          value={formatPercent(folio.absolute_return)}
        />
        <TooltipRow label="XIRR" value={formatPercent(folio.xirr)} />
        <TooltipRow
          label={benchmarkLabel}
          value={formatPercent(benchmarkReturnValue)}
        />
        <TooltipRow
          label="Difference"
          value={formatPercent(diffValue)}
          valueClass={differenceClass}
        />
        <div className="flex items-center justify-between gap-3 pt-0.5">
          <span className="text-parchment-400">Status</span>
          <span className={`font-semibold ${statusTextClass(folio.performance)}`}>
            {performanceLabel(folio.performance)}
          </span>
        </div>
      </div>

      {isAvailable && folio.holding_period !== null && folio.holding_period < 90 && (
        <p className="mt-2 line-clamp-3 border-t border-warm-100/15 pt-2 text-[10px] leading-4 text-amber-300">
          Annualized XIRR over a very short holding period ({folio.holding_period} day{folio.holding_period === 1 ? "" : "s"}); not representative of long-term performance.
        </p>
      )}

      {isXirrNotAvailable && (
        <p className="mt-2 line-clamp-2 border-t border-warm-100/15 pt-2 text-[10px] leading-4 text-amber-300">
          XIRR could not be calculated from the available cash flows and valuation.
        </p>
      )}

      {folio.benchmark_tri_difference === null &&
        folio.benchmark_comparison_note && (
          <p className="mt-2 line-clamp-2 border-t border-warm-100/15 pt-2 text-[10px] leading-4 text-parchment-400">
            {folio.benchmark_comparison_note}
          </p>
        )}
      {(folio.benchmark_missing_date_count ?? 0) > 0 ? (
        <p className="mt-1 text-[10px] font-medium leading-4 text-amber-300">
          {folio.benchmark_missing_date_count?.toLocaleString("en-IN")} local
          benchmark date(s) missing. Select the folio for details.
        </p>
      ) : null}
    </div>
  );
}'''

# Replace
new_content = content[:start] + new_function + content[end:]

with open('apps/web/src/components/BenchmarkGraph.tsx', 'w') as f:
    f.write(new_content)

print("Replacement done!")