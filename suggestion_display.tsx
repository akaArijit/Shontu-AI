{suggestion && item.review_status !== "reviewed" ? (
          <div className="mt-2 rounded-lg border border-amber-400/25 bg-amber-400/[0.07] px-2.5 py-2">
            <p className="text-[11px] text-amber-200">
              Suggested: <strong className="font-semibold">{suggestion}</strong>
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
            {value !== suggestion && (
              <button
                className="mt-1.5 text-[11px] font-semibold text-amber-200 underline decoration-amber-300/40 underline-offset-2 hover:text-amber-100"
                disabled={busy}
                onClick={() => setValue(suggestion)}
                type="button"
              >
                Use suggestion
              </button>
            )}
          </div>
        ) : null}