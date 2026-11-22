<section id="unmapped-schemes" className="panel overflow-hidden">
            <div className="border-b border-warm-100/15 px-5 py-4">
              <h2 className="text-base font-semibold text-parchment-100">
                2. Unmapped schemes — apply suggestions in bulk
              </h2>
              <p className="mt-1 max-w-4xl text-xs text-parchment-400">
                These schemes have no benchmark mapping. High-confidence suggestions are shown
                where available. Select schemes and apply a benchmark in bulk.
              </p>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[1380px] border-collapse text-left text-sm">
                <thead className="bg-ink-900/80 text-[11px] uppercase tracking-[0.14em] text-parchment-400">
                  <tr>
                    <th className="w-10 px-3 py-3">
                      <input
                        aria-label="Select all unmapped schemes"
                        checked={unmappedAllSelected}
                        className="h-4 w-4 cursor-pointer accent-copper-500"
                        onChange={() =>
                          setUnmappedSelected(
                            unmappedAllSelected ? new Set() : new Set(unmappedSchemeIds)
                          )
                        }
                        type="checkbox"
                      />
                    </th>
                    <th className="px-4 py-3 font-semibold">Scheme</th>
                    <th className="px-4 py-3 text-right font-semibold">Folios</th>
                    <th className="px-4 py-3 font-semibold">Suggested benchmark</th>
                    <th className="px-4 py-3 font-semibold">Confidence</th>
                    <th className="px-4 py-3 font-semibold">Reason</th>
                    <th className="px-4 py-3 font-semibold">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-warm-100/10">
                  {unmappedMappings.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="px-5 py-8 text-center text-sm text-parchment-400">
                        All schemes are mapped.
                      </td>
                    </tr>
                  ) : (
                    unmappedMappings.map((item) => (
                      <tr
                        key={item.scheme_id}
                        className={`align-top transition-colors ${
                          unmappedSelected.has(item.scheme_id)
                            ? "bg-copper-500/[0.07]"
                            : "hover:bg-parchment-50/[0.035]"
                        }`}
                      >
                        <td className="w-10 px-3 py-3">
                          <input
                            aria-label={`Select ${item.scheme_name} for bulk mapping`}
                            checked={unmappedSelected.has(item.scheme_id)}
                            className="h-4 w-4 cursor-pointer accent-copper-500"
                            onChange={() =>
                              setUnmappedSelected((current) =>
                                unmappedSelected.has(item.scheme_id)
                                  ? (() => { const next = new Set(current); next.delete(item.scheme_id); return next; })()
                                  : new Set(current).add(item.scheme_id)
                              )
                            }
                            type="checkbox"
                          />
                        </td>
                        <td className="max-w-[330px] px-4 py-4">
                          <p className="font-medium text-parchment-100">{item.scheme_name}</p>
                          <p className="mt-1 break-words font-mono text-[11px] leading-5 text-parchment-400">
                            {item.normalized_scheme_name}
                          </p>
                        </td>
                        <td className="px-4 py-4 text-right">
                          <p className="tabular-nums text-sm text-parchment-200">
                            {item.folio_count.toLocaleString("en-IN")}
                          </p>
                          <p className="text-[10px] uppercase tracking-[0.1em] text-parchment-500">
                            {item.folio_count === 1 ? "folio" : "folios"}
                          </p>
                        </td>
                        <td className="min-w-[280px] px-4 py-4">
                          {item.suggested_benchmark && item.review_status !== "reviewed" ? (
                            <div className="mt-2 rounded-lg border border-amber-400/25 bg-amber-400/[0.07] px-2.5 py-2">
                              <p className="text-[11px] text-amber-200">
                                Suggested: <strong className="font-semibold">{item.suggested_benchmark}</strong>
                              </p>
                              <p className="mt-0.5 text-[10px] leading-4 text-amber-200/70">
                                {item.suggestion_keyword
                                  ? `Matched “${item.suggestion_keyword}” in the scheme name.`
                                  : `${item.suggestion_source ?? "Automatic suggestion"} from the import.`}
                              </p>
                              {item.suggestion_reason && (
                                <p className="mt-0.5 text-[10px] leading-4 text-amber-200/60">
                                  Reason: {item.suggestion_reason}
                                  {item.suggestion_confidence && (
                                    <span className="ml-1.5 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] font-medium
                                      {item.suggestion_confidence === 'high' ? 'bg-emerald-400/20 text-emerald-300' :
                                       item.suggestion_confidence === 'medium' ? 'bg-amber-400/20 text-amber-300' :
                                       'bg-rose-400/20 text-rose-300'}">
                                    {item.suggestion_confidence.toUpperCase()}
                                  </span>
                                  )}
                                  {item.suggestion_match_type && (
                                    <span className="ml-1.5 text-[9px] text-amber-300/70">
                                      ({item.suggestion_match_type.replace('_', ' ')})
                                    </span>
                                  )}
                                </p>
                              )}
                            </div>
                          ) : (
                            <p className="text-[11px] text-parchment-400">No suggestion available</p>
                          )}
                        </td>
                        <td className="px-4 py-4 text-center">
                          {item.suggestion_confidence && (
                            <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] font-medium
                              ${item.suggestion_confidence === 'high' ? 'bg-emerald-400/20 text-emerald-300' :
                               item.suggestion_confidence === 'medium' ? 'bg-amber-400/20 text-amber-300' :
                               'bg-rose-400/20 text-rose-300'}`}>
                            {item.suggestion_confidence.toUpperCase()}
                          </span>
                          )}
                        </td>
                        <td className="px-4 py-4 text-[11px] text-parchment-500 max-w-[200px] truncate">
                          {item.suggestion_reason ?? "—"}
                        </td>
                        <td className="px-4 py-4 text-right">
                          {item.suggested_benchmark && item.review_status !== "reviewed" ? (
                            <button
                              className="btn-primary whitespace-nowrap px-3 py-1.5 text-xs"
                              disabled={busy || unmappedSelected.size === 0}
                              onClick={() => void handleUnmappedBulkApply(item.suggested_benchmark!)}
                              type="button"
                            >
                              Apply {item.suggested_benchmark}
                            </button>
                          ) : null}
                        </td>
                      </tr>
                    ))}
                  )}
                </tbody>
              </table>
            </div>
            <div className="flex flex-col gap-3 border-b border-warm-100/15 px-5 py-4 lg:flex-row lg:items-end lg:justify-between">
              <div className="flex flex-wrap items-center gap-3 border-b border-warm-100/15 px-5 py-3 text-xs text-parchment-400 lg:border-0 lg:p-0">
                <span>
                  {unmappedMappings.length} unmapped scheme(s)
                  {unmappedSelected.size > 0 && (
                    <> · {unmappedSelected.size.toLocaleString("en-IN")} selected ·{" "}
                    {unmappedMappings.filter(i => unmappedSelected.has(i.scheme_id)).reduce((sum, i) => sum + i.folio_count, 0).toLocaleString("en-IN")} folios
                    </>
                  }
                </span>
                <button
                  className="font-medium text-copper-300 hover:text-copper-200 disabled:cursor-not-allowed disabled:text-parchment-600"
                  disabled={busy || unmappedSelected.size === 0}
                  onClick={() => setUnmappedSelected(new Set())}
                  type="button"
                >
                  Clear
                </button>
                <button
                  className="font-medium text-copper-300 hover:text-copper-200 disabled:cursor-not-allowed disabled:text-parchment-600"
                  disabled={busy || unmappedMappings.length === 0}
                  onClick={() =>
                    setUnmappedSelected(new Set(unmappedSchemeIds))
                  }
                  type="button"
                >
                  Select all ({unmappedMappings.length.toLocaleString("en-IN")})
                </button>
              </div>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                <SearchableSelect
                  label="Benchmark for selected unmapped schemes"
                  options={mappings?.available_benchmarks ?? []}
                  value={unmappedBulkBenchmark}
                  onChange={setUnmappedBulkBenchmark}
                  placeholder="Benchmark for selected schemes…"
                />
                <button
                  className="btn-primary whitespace-nowrap px-3 py-2 text-xs"
                  disabled={
                    busy || unmappedSelected.size === 0 || !unmappedBulkBenchmark
                  }
                  onClick={() => void handleUnmappedBulkApply()}
                  title="Apply one benchmark to every selected unmapped scheme and all of their folios"
                  type="button"
                >
                  {busy ? "Applying…" : "Apply to selected"}
                </button>
              </div>
            </div>
          </section>