#!/usr/bin/env python3
"""Generate the properly indented replacement code for dashboard.py"""

# Base indentation (8 spaces = one level inside the for loop)
BASE = "        "

def indent(code: str, level: int = 1) -> str:
    """Add indentation to code."""
    prefix = BASE * level
    lines = code.split('\n')
    result = []
    for line in lines:
        if line.strip() == '':
            result.append('')
        else:
            result.append(BASE * level + line.lstrip())
    return '\n'.join(result)


# Generate the replacement code
replacement = f'''{BASE}benchmark_return = None
{BASE}benchmark_return_type = None
{BASE}benchmark_value = None
{BASE}benchmark_difference = None
{BASE}benchmark_note = None
{BASE}comparison_method = None
{BASE}folio_comparison_return = None
{BASE}folio_comparison_return_type: str | None = None
{BASE}benchmark_xirr = None
{BASE}benchmark_tri_return = None
{BASE}benchmark_tri_difference = None
{BASE}benchmark_missing_dates: list[date] = []

{BASE}# --- NEW CLASSIFICATION SYSTEM ---
{BASE}# Classify folio into exactly one primary comparison status
{BASE}classification = classify_folio_comparison(
{BASE}    dated_transactions=dated_transactions,
{BASE}    metrics=metrics,
{BASE}    benchmark_name=benchmark_name,
{BASE}    benchmark_status=benchmark_status,
{BASE}    benchmark_levels=benchmark_levels,
{BASE}    valuation_date=valuation_date,
{BASE})

{BASE}comparison_type = classification["comparison_type"]
{BASE}return_type = classification["return_type"]
{BASE}return_source = classification["return_source"]
{BASE}cannot_assess_reason = classification["cannot_assess_reason"]
{BASE}benchmark_comparison_status = classification["benchmark_comparison_status"]
{BASE}benchmark_note = classification["benchmark_note"]

{BASE}# Initialize variables
{BASE}benchmark_return = None
{BASE}benchmark_return_type = None
{BASE}benchmark_value = None
{BASE}benchmark_difference = None
{BASE}comparison_method = None
{BASE}folio_comparison_return = None
{BASE}folio_comparison_return_type: str | None = None
{BASE}benchmark_xirr = None
{BASE}benchmark_tri_return = None
{BASE}benchmark_tri_difference = None
{BASE}benchmark_missing_dates: list[date] = []

{BASE}# --- Compute benchmark returns based on classification ---
{BASE}levels = benchmark_levels.get(normalize_header(benchmark_name), {{}})
{BASE}has_benchmark_levels = len(levels) > 0
{BASE}benchmark_key = normalize_header(benchmark_name)

{BASE}if comparison_type == ComparisonType.REAL_COMPARISON:
{BASE}    # REAL_COMPARISON: Use existing logic for XIRR/absolute return calculations
{BASE}    if dated_transactions:
{BASE}        gross_flows = [
{BASE}            item
{BASE}            for item in dated_transactions
{BASE}            if item.kind in {{"purchase", "sip", "switch_in"}}
{BASE}        ]
{BASE}        outflow_flows = [
{BASE}            item
{BASE}            for item in dated_transactions
{BASE}            if item.kind in {{"redemption", "switch_out"}}
{BASE}        ]
{BASE}        is_lump_sum = (
{BASE}            len(gross_flows) == 1
{BASE}            and gross_flows[0].kind == "purchase"
{BASE}            and not outflow_flows
{BASE}        )
{BASE}        if is_lump_sum:
{BASE}            # Single purchase: absolute_return is a valid period return
{BASE}            folio_comparison_return = metrics["absolute_return"]
{BASE}            folio_comparison_return_type = "absolute"
{BASE}        else:
{BASE}            # SIP or multiple cash flows: XIRR is the correct annualized return
{BASE}            if metrics.get("xirr") is not None:
{BASE}                folio_comparison_return = metrics["xirr"]
{BASE}            folio_comparison_return_type = "xirr"
{BASE}        else:
{BASE}            # Single SIP or insufficient cash flows for XIRR
{BASE}            folio_comparison_return = metrics["absolute_return"]
{BASE}            folio_comparison_return_type = "absolute_approx"

{BASE}    # Now compute benchmark return using existing logic for REAL_COMPARISON
{BASE}    if not levels:
{BASE}        benchmark_missing_dates = []
{BASE}        if is_lump_sum:
{BASE}            required_dates = {{gross_flows[0].flow_date, valuation_date}}
{BASE}        else:
{BASE}            required_dates = {{
{BASE}                item.flow_date
{BASE}                for item in dated_transactions
{BASE}                if item.flow_date is not None
{BASE}            }} | {{valuation_date}}
{BASE}        benchmark_missing_dates = sorted(required_dates)
{BASE}        benchmark_comparison_status = "levels_missing"
{BASE}        benchmark_note = f"No local benchmark levels are imported for {{benchmark_name}}."
{BASE}    elif is_lump_sum:
{BASE}        comparison_method = "point_to_point"
{BASE}        benchmark_return_type = "absolute"
{BASE}        result = point_to_point_return(
{BASE}            levels,
{BASE}            gross_flows[0].flow_date,
{BASE}            valuation_date,
{BASE}        )
{BASE}        benchmark_return = result.get("return")
{BASE}        benchmark_note = result.get("message")
{BASE}        benchmark_missing_dates = result.get("missing_dates", [])
{BASE}        if result.get("status") != "available":
{BASE}            benchmark_comparison_status = "levels_missing"
{BASE}        elif folio_comparison_return is None:
{BASE}            benchmark_comparison_status = "folio_return_unavailable"
{BASE}            benchmark_note = (
{BASE}                "The folio absolute return is unavailable, so a comparison "
{BASE}                "cannot be shown."
{BASE}            )
{BASE}        else:
{BASE}            benchmark_comparison_status = "available"
{BASE}            benchmark_difference = (
{BASE}                float(folio_comparison_return) - float(benchmark_return)
{BASE}            )
{BASE}            # Calculate TRI return for the same period
{BASE}            tri_result = point_to_point_return_partial(
{BASE}                levels,
{BASE}                gross_flows[0].flow_date,
{BASE}                valuation_date,
{BASE}            )
{BASE}            if tri_result.get("status") == "available":
{BASE}                tri_return_val = tri_result.get("return")
{BASE}                if tri_return_val is not None:
{BASE}                    benchmark_tri_return = float(tri_return_val)
{BASE}                if folio_comparison_return is not None and benchmark_tri_return is not None:
{BASE}                    benchmark_tri_difference = round(float(folio_comparison_return) - benchmark_tri_return, 2)
{BASE}                else:
{BASE}                benchmark_tri_return = None
{BASE}                benchmark_tri_difference = None
{BASE}        else:
{BASE}            comparison_method = "cash_flow_xirr"
{BASE}            benchmark_return_type = "xirr"
{BASE}            result = simulate_benchmark(
{BASE}            metrics["cash_flows"], levels, valuation_date
{BASE}        )
{BASE}        benchmark_return = result.get("xirr")
{BASE}        benchmark_value = result.get("current_value")
{BASE}        benchmark_note = result.get("message")
{BASE}        benchmark_xirr = benchmark_return
{BASE}        benchmark_missing_dates = result.get("missing_dates", [])

{BASE}        # Initialize comparison status
{BASE}        benchmark_comparison_status = None

{BASE}        # Determine benchmark return and comparison status
{BASE}        def try_point_to_point_fallback():
{BASE}            """Try point-to-point absolute return as fallback."""
{BASE}            first_investment_date = metrics.get("first_investment_date")
{BASE}            if first_investment_date is not None:
{BASE}                tri_result = point_to_point_return_partial(
{BASE}                    levels,
{BASE}                    first_investment_date,
{BASE}                    valuation_date,
{BASE}                )
{BASE}                if tri_result.get("status") == "available":
{BASE}                    return tri_result.get("return"), tri_result.get("note")
{BASE}            return None, None

{BASE}        status = result.get("status")
{BASE}        if status == "available" and benchmark_return is not None:
{BASE}            # Benchmark XIRR succeeded
{BASE}            benchmark_comparison_status = "available"
{BASE}        elif status == "available" and benchmark_return is None:
{BASE}            # All levels present but XIRR solver failed to converge
{BASE}            # Try point-to-point fallback
{BASE}            fallback_return, fallback_note = try_point_to_point_fallback()
{BASE}            if fallback_return is not None:
{BASE}                benchmark_return = fallback_return
{BASE}            benchmark_return_type = "absolute"
{BASE}            comparison_method = "point_to_point_fallback"
{BASE}            benchmark_note = fallback_note or (
{BASE}                "Benchmark XIRR unavailable; using point-to-point absolute return over holding period."
{BASE}            )
{BASE}            benchmark_comparison_status = "available"
{BASE}        else:
{BASE}            benchmark_comparison_status = "xirr_unavailable"
{BASE}            benchmark_note = (
{BASE}                "The benchmark XIRR could not be solved from the available "
{BASE}                "dates and levels."
{BASE}            )
{BASE}        elif status == "levels_missing":
{BASE}            # Check if ONLY valuation date is missing (not cash flow dates)
{BASE}            missing_dates = result.get("missing_dates", [])
{BASE}            only_valuation_missing = (
{BASE}                len(missing_dates) == 1 and missing_dates[0] == valuation_date
{BASE}            )
{BASE}            if only_valuation_missing:
{BASE}                # Only valuation date missing - try point-to-point fallback
{BASE}            fallback_return, fallback_note = try_point_to_point_fallback()
{BASE}            if fallback_return is not None:
{BASE}                benchmark_return = fallback_return
{BASE}                benchmark_return_type = "absolute"
{BASE}                comparison_method = "point_to_point_fallback"
{BASE}                benchmark_note = fallback_note or (
{BASE}                    "Benchmark level for valuation date missing; using point-to-point absolute return over holding period."
{BASE}                )
{BASE}                benchmark_comparison_status = "available"
{BASE}            else:
{BASE}            benchmark_comparison_status = "levels_missing"
{BASE}            benchmark_note = result.get("message")
{BASE}        else:
{BASE}            # Cash flow dates are missing - cannot compute XIRR or fallback
{BASE}            benchmark_comparison_status = "levels_missing"
{BASE}            benchmark_note = result.get("message")
{BASE}        else:
{BASE}        benchmark_comparison_status = "levels_missing"
{BASE}        benchmark_note = result.get("message") or "Benchmark levels missing."

{BASE}        # Now determine final comparison status
{BASE}        if benchmark_comparison_status not in {{"levels_missing", "xirr_unavailable", "folio_return_unavailable"}}:
{BASE}            # benchmark_return is now available (either from XIRR or fallback)
{BASE}            if folio_comparison_return is None:
{BASE}                benchmark_comparison_status = "folio_return_unavailable"
{BASE}                benchmark_note = (
{BASE}                    "The folio return is unavailable, so a comparison cannot be "
{BASE}                    "shown."
{BASE}                )
{BASE}            else:
{BASE}                # Ensure return types match for valid comparison
{BASE}                # XIRR (annualized) should only compare with XIRR
{BASE}                # Absolute/period return should only compare with absolute/period return
{BASE}                # When benchmark falls back to absolute return and holding period is very short,
{BASE}                # also fall back folio to absolute for consistency
{BASE}                holding_period = metrics.get("holding_period")
{BASE}                short_holding = holding_period is not None and holding_period < 90
{BASE}                benchmark_uses_fallback = (
{BASE}                    benchmark_return_type == "absolute"
{BASE}                    and comparison_method == "point_to_point_fallback"
{BASE}                )

{BASE}                # Treat absolute_approx same as absolute for comparison purposes
{BASE}                folio_ret_type = folio_comparison_return_type
{BASE}                if folio_ret_type == "absolute_approx":
{BASE}                    folio_ret_type = "absolute"

{BASE}                if folio_ret_type == "xirr" and benchmark_return_type == "xirr":
{BASE}                    benchmark_comparison_status = "available"
{BASE}                elif folio_ret_type == "absolute" and benchmark_return_type == "absolute":
{BASE}                benchmark_comparison_status = "available"
{BASE}                elif (
{BASE}                    folio_ret_type == "xirr"
{BASE}                    and benchmark_uses_fallback
{BASE}                    and short_holding
{BASE}                ):
{BASE}                    # Benchmark fell back to absolute return due to missing valuation date
{BASE}                    # For very short holding periods, XIRR is unreliable anyway.
{BASE}                    # Fall back folio to absolute return for consistent comparison.
{BASE}                    folio_comparison_return = metrics["absolute_return"]
{BASE}                    folio_comparison_return_type = "absolute"
{BASE}                    benchmark_comparison_status = "available"
{BASE}                    benchmark_note = (
{BASE}                        "Short holding period; both folio and benchmark use period return."
{BASE}            )
{BASE}                else:
{BASE}                # Mismatched return types - cannot compare
{BASE}                benchmark_comparison_status = "return_type_mismatch"
{BASE}                benchmark_note = (
{BASE}                    f"Folio return ({{folio_comparison_return_type}}) and benchmark return "
{BASE}                    f"({{benchmark_return_type}}) use different methodologies; comparison not shown."
{BASE}                )

{BASE}                if benchmark_comparison_status == "available":
{BASE}                    benchmark_difference = (
{BASE}                        float(folio_comparison_return) - float(benchmark_return)
{BASE}                    )
{BASE}                # Calculate TRI return over the folio's exact holding period
{BASE}                first_investment_date = metrics.get("first_investment_date")
{BASE}                if first_investment_date is not None:
{BASE}                    tri_result = point_to_point_return_partial(
{BASE}                        levels,
{BASE}                        first_investment_date,
{BASE}                        valuation_date,
{BASE}                    )
{BASE}                if tri_result.get("status") == "available":
{BASE}                    benchmark_tri_return = tri_result.get("return")
{BASE}                    if folio_comparison_return is not None and benchmark_tri_return is not None:
{BASE}                        benchmark_tri_difference = round(float(folio_comparison_return) - float(benchmark_tri_return), 2)
{BASE}                else:
{BASE}                    benchmark_tri_return = None
{BASE}                    benchmark_tri_difference = None
{BASE}            else:
{BASE}                benchmark_tri_return = None
{BASE}            benchmark_tri_difference = None

{BASE}elif comparison_type == ComparisonType.BENCHMARK_REFERENCE_HOLDING_PERIOD:
{BASE}    # BENCHMARK_REFERENCE_HOLDING_PERIOD: Use benchmark return over holding period
{BASE}    # Has first_investment_date but no real return
{BASE}    if not levels:
{BASE}        benchmark_comparison_status = "levels_missing"
{BASE}        benchmark_note = f"No local benchmark levels are imported for {{benchmark_name}}."
{BASE}    else:
{BASE}        first_investment_date = metrics["first_investment_date"]
{BASE}        bench_return, bench_note = _get_benchmark_period_return(levels, first_investment_date, valuation_date, benchmark_key)
{BASE}        if bench_return is not None:
{BASE}            folio_comparison_return = bench_return
{BASE}            folio_comparison_return_type = "benchmark_holding"
{BASE}        benchmark_return = bench_return
{BASE}        benchmark_return_type = "benchmark_holding"
{BASE}        benchmark_comparison_status = "available"
{BASE}        benchmark_note = bench_note or f"Benchmark reference: return over holding period {{first_investment_date}} to {{valuation_date}}"
{BASE}        benchmark_difference = 0  # No folio return to compare
{BASE}    else:
{BASE}        # Fall back to 5-year average
{BASE}        bench_return, bench_note = _get_benchmark_average_return(levels, 5, valuation_date, benchmark_key)
{BASE}        if bench_return is not None:
{BASE}            folio_comparison_return = bench_return
{BASE}            folio_comparison_return_type = "benchmark_5y"
{BASE}        benchmark_return = bench_return
{BASE}        benchmark_return_type = "benchmark_5y"
{BASE}        benchmark_comparison_status = "available"
{BASE}        benchmark_note = bench_note or f"Benchmark 5-year average used (holding period data unavailable)"
{BASE}        benchmark_difference = 0
{BASE}    else:
{BASE}        benchmark_comparison_status = "levels_missing"
{BASE}        benchmark_note = "Benchmark data unavailable for holding period."

{BASE}elif comparison_type == ComparisonType.BENCHMARK_REFERENCE_5Y_AVERAGE:
{BASE}    # BENCHMARK_REFERENCE_5Y_AVERAGE: Use 5-year benchmark average
{BASE}    if not levels:
{BASE}        benchmark_comparison_status = "levels_missing"
{BASE}        benchmark_note = f"No local benchmark levels are imported for {{benchmark_name}}."
{BASE}    else:
{BASE}        bench_return, bench_note = _get_benchmark_average_return(levels, 5, valuation_date, benchmark_key)
{BASE}        if bench_return is not None:
{BASE}            folio_comparison_return = bench_return
{BASE}        folio_comparison_return_type = "benchmark_5y"
{BASE}        benchmark_return = bench_return
{BASE}        benchmark_return_type = "benchmark_5y"
{BASE}        benchmark_comparison_status = "available"
{BASE}        benchmark_note = bench_note or f"Benchmark 5-year average return used (no transaction history)"
{BASE}        benchmark_difference = 0
{BASE}    else:
{BASE}        benchmark_comparison_status = "levels_missing"
{BASE}        benchmark_note = "Benchmark data unavailable for 5-year average."

{BASE}else:  # CANNOT_ASSESS
{BASE}    # No benchmark mapping, unsupported benchmark, missing TRI levels, etc.
{BASE}    # benchmark_comparison_status and benchmark_note already set by classification
{BASE}    pass

{BASE}# For benchmark reference types, set comparison_method
{BASE}if comparison_type in {{ComparisonType.BENCHMARK_REFERENCE_HOLDING_PERIOD, ComparisonType.BENCHMARK_REFERENCE_5Y_AVERAGE}}:
{BASE}    comparison_method = "benchmark_reference"

{BASE}# For benchmark reference types, TRI difference is 0 (folio = benchmark)
{BASE}if comparison_type in {{ComparisonType.BENCHMARK_REFERENCE_HOLDING_PERIOD, ComparisonType.BENCHMARK_REFERENCE_5Y_AVERAGE}}:
{BASE}    benchmark_tri_return = folio_comparison_return
{BASE}    benchmark_tri_difference = 0
{BASE}    # No TRI difference calculation needed for benchmark references

{BASE}# Add benchmark note to notes if not available
{BASE}if benchmark_note and benchmark_comparison_status != "available":
{BASE}    notes.append(benchmark_note)

{BASE}folio_rows.append(
{BASE}    {{
{BASE}        "id": folio.id,
{BASE}        "client_id": folio.client_id,
{BASE}        "client_name": client_name,
{BASE}        "client_iwell_code": (
{BASE}            folio.client.iwell_code
{BASE}            if folio.client
{BASE}            else folio.source_iwell_code
{BASE}        ),
{BASE}        "folio_number": folio.folio_number,
{BASE}        "scheme_name": scheme_name,
{BASE}        "folio_type": folio.folio_type or "Not available",
{BASE}        "units": _number(folio.units),
{BASE}        "aum": _number(folio.aum),
{BASE}        "value_date": folio.value_date.isoformat() if folio.value_date else None,
{BASE}        "benchmark_name": benchmark_name,
{BASE}        "benchmark_status": benchmark_status,
{BASE}        "match_status": folio.match_status,
{BASE}        "match_note": folio.match_note,
{BASE}        "invested_amount": _number(metrics["gross_invested"]),
{BASE}        "gross_invested": _number(metrics["gross_invested"]),
{BASE}        "net_invested": _number(metrics["net_invested"]),
{BASE}        "redemption_proceeds": _number(metrics["redemption_proceeds"]),
{BASE}        "switch_out_proceeds": _number(metrics["switch_out_proceeds"]),
{BASE}        "absolute_return": _number(metrics["absolute_return"]),
{BASE}        "holding_period": metrics["holding_period"],
{BASE} "first_investment_date": (
{BASE}     metrics["first_investment_date"].isoformat()
{BASE}     if metrics["first_investment_date"]
{BASE}     else None
{BASE}),
{BASE} "xirr": metrics["xirr"],
{BASE} "benchmark_xirr": benchmark_xirr,
{BASE} "benchmark_return": (
{BASE}     float(benchmark_return) if benchmark_return is not None else None
{BASE}),
{BASE} "benchmark_return_type": benchmark_return_type,
{BASE} "folio_comparison_return": (
{BASE}     float(folio_comparison_return)
{BASE}     if folio_comparison_return is not None
{BASE}     else None
{BASE}),
{BASE} "folio_comparison_return_type": folio_comparison_return_type,
{BASE} "benchmark_difference": (
{BASE}     float(benchmark_difference)
{BASE}     if benchmark_difference is not None
{BASE}     else None
{BASE}),
{BASE} "benchmark_current_value": _number(benchmark_value),
{BASE} "benchmark_comparison_status": benchmark_comparison_status,
{BASE} "benchmark_comparison_method": comparison_method,
{BASE} "benchmark_comparison_note": benchmark_note,
{BASE} "benchmark_missing_dates": [
{BASE}     item.isoformat() for item in benchmark_missing_dates[:12]
{BASE} ],
{BASE} "benchmark_missing_date_count": len(benchmark_missing_dates),
{BASE} "benchmark_tri_return": (
{BASE}     float(benchmark_tri_return)
{BASE}     if benchmark_tri_return is not None
{BASE} else None
{BASE}),
{BASE} "benchmark_tri_difference": (
{BASE}     float(benchmark_tri_difference)
{BASE}     if benchmark_tri_difference is not None
{BASE} else None
{BASE}),
{BASE} "transaction_count": metrics["transaction_count"],
{BASE} "switch_review_count": switch_review_count,
{BASE} "missing_date_count": metrics["missing_date_count"],
{BASE} "missing_amount_count": metrics["missing_amount_count"],
{BASE} "unknown_transaction_count": metrics["unknown_count"],
{BASE} "notes": notes,
{BASE} # --- NEW FIELDS ---
{BASE} "comparison_type": comparison_type,
{BASE} "return_type": return_type,
{BASE} "return_source": return_source,
{BASE} "cannot_assess_reason": cannot_assess_reason,
{BASE}            }}
{BASE}    )
{BASE}

# Write the generated replacement
with open('replacement_generated.py', 'w') as f:
    f.write(replacement)
print("Generated replacement_generated.py")
print(f"Total length: {len(replacement)} chars")
print("First few lines:")
print(replacement[:500])