            benchmark_return = None
                    benchmark_return_type = None
                    benchmark_value = None
                    benchmark_difference = None
                    benchmark_note = None
                    comparison_method = None
                    folio_comparison_return = None
                    folio_comparison_return_type: str | None = None
                    benchmark_xirr = None
                    benchmark_tri_return = None
                    benchmark_tri_difference = None
                    benchmark_missing_dates: list[date] = []

                    # --- NEW CLASSIFICATION SYSTEM ---
                    # Classify folio into exactly one primary comparison status
                    classification = classify_folio_comparison(
                        dated_transactions=dated_transactions,
                        metrics=metrics,
                        benchmark_name=benchmark_name,
                        benchmark_status=benchmark_status,
                        benchmark_levels=benchmark_levels,
                        valuation_date=valuation_date,
                    )

                    comparison_type = classification["comparison_type"]
                    return_type = classification["return_type"]
                    return_source = classification["return_source"]
                    cannot_assess_reason = classification["cannot_assess_reason"]
                    benchmark_comparison_status = classification["benchmark_comparison_status"]
                    benchmark_note = classification["benchmark_note"]

                    # Initialize variables
                    benchmark_return = None
                    benchmark_return_type = None
                    benchmark_value = None
                    benchmark_difference = None
                    comparison_method = None
                    folio_comparison_return = None
                    folio_comparison_return_type: str | None = None
                    benchmark_xirr = None
                    benchmark_tri_return = None
                    benchmark_tri_difference = None
                    benchmark_missing_dates: list[date] = []

                    # --- Compute benchmark returns based on classification ---
                    levels = benchmark_levels.get(normalize_header(benchmark_name), {})
                    has_benchmark_levels = len(levels) > 0
                    benchmark_key = normalize_header(benchmark_name)

                    if comparison_type == ComparisonType.REAL_COMPARISON:
                        # REAL_COMPARISON: Use existing logic for XIRR/absolute return calculations
                        if dated_transactions:
                            gross_flows = [
                                item
                                for item in dated_transactions
                                if item.kind in {"purchase", "sip", "switch_in"}
                            ]
                            outflow_flows = [
                                item
                                for item in dated_transactions
                                if item.kind in {"redemption", "switch_out"}
                            ]
                            is_lump_sum = (
                                len(gross_flows) == 1
                                and gross_flows[0].kind == "purchase"
                                and not outflow_flows
                            )
                            if is_lump_sum:
                                # Single purchase: absolute_return is a valid period return
                                folio_comparison_return = metrics["absolute_return"]
                                folio_comparison_return_type = "absolute"
                            else:
                                # SIP or multiple cash flows: XIRR is the correct annualized return
                                if metrics.get("xirr") is not None:
                                    folio_comparison_return = metrics["xirr"]
                                    folio_comparison_return_type = "xirr"
                                else:
                                    # Single SIP or insufficient cash flows for XIRR
                                    folio_comparison_return = metrics["absolute_return"]
                                    folio_comparison_return_type = "absolute_approx"

                        # Now compute benchmark return using existing logic for REAL_COMPARISON
                        if not levels:
                            benchmark_missing_dates = []
                            if is_lump_sum:
                                required_dates = {gross_flows[0].flow_date, valuation_date}
                            else:
                                required_dates = {
                                    item.flow_date
                                    for item in dated_transactions
                                    if item.flow_date is not None
                                } | {valuation_date}
                            benchmark_missing_dates = sorted(required_dates)
                            benchmark_comparison_status = "levels_missing"
                            benchmark_note = f"No local benchmark levels are imported for {benchmark_name}."
                        elif is_lump_sum:
                            comparison_method = "point_to_point"
                            benchmark_return_type = "absolute"
                            result = point_to_point_return(
                                levels,
                                gross_flows[0].flow_date,
                                valuation_date,
                            )
                            benchmark_return = result.get("return")
                            benchmark_note = result.get("message")
                            benchmark_missing_dates = result.get("missing_dates", [])
                            if result.get("status") != "available":
                                benchmark_comparison_status = "levels_missing"
                            elif folio_comparison_return is None:
                                benchmark_comparison_status = "folio_return_unavailable"
                                benchmark_note = (
                                    "The folio absolute return is unavailable, so a comparison "
                                    "cannot be shown."
                                )
                            else:
                                benchmark_comparison_status = "available"
                                benchmark_difference = (
                                    float(folio_comparison_return) - float(benchmark_return)
                                )
                                # Calculate TRI return for the same period
                                tri_result = point_to_point_return_partial(
                                    levels,
                                    gross_flows[0].flow_date,
                                    valuation_date,
                                )
                                if tri_result.get("status") == "available":
                                    tri_return_val = tri_result.get("return")
                                    if tri_return_val is not None:
                                        benchmark_tri_return = float(tri_return_val)
                                    if folio_comparison_return is not None and benchmark_tri_return is not None:
                                        benchmark_tri_difference = round(float(folio_comparison_return) - benchmark_tri_return, 2)
                                    else:
                                        benchmark_tri_return = None
                                        benchmark_tri_difference = None
                                else:
                                    benchmark_tri_return = None
                                    benchmark_tri_difference = None
                        else:
                            comparison_method = "cash_flow_xirr"
                            benchmark_return_type = "xirr"
                            result = simulate_benchmark(
                                metrics["cash_flows"], levels, valuation_date
                            )
                            benchmark_return = result.get("xirr")
                            benchmark_value = result.get("current_value")
                            benchmark_note = result.get("message")
                            benchmark_xirr = benchmark_return
                            benchmark_missing_dates = result.get("missing_dates", [])

                            # Initialize comparison status
                            benchmark_comparison_status = None

                            # Determine benchmark return and comparison status
                            def try_point_to_point_fallback():
                                """Try point-to-point absolute return as fallback."""
                                first_investment_date = metrics.get("first_investment_date")
                                if first_investment_date is not None:
                                    tri_result = point_to_point_return_partial(
                                        levels,
                                        first_investment_date,
                                        valuation_date,
                                    )
                                    if tri_result.get("status") == "available":
                                        return tri_result.get("return"), tri_result.get("note")
                                return None, None

                            status = result.get("status")
                            if status == "available" and benchmark_return is not None:
                                # Benchmark XIRR succeeded
                                benchmark_comparison_status = "available"
                            elif status == "available" and benchmark_return is None:
                                # All levels present but XIRR solver failed to converge
                                # Try point-to-point fallback
                                fallback_return, fallback_note = try_point_to_point_fallback()
                                if fallback_return is not None:
                                    benchmark_return = fallback_return
                                    benchmark_return_type = "absolute"
                                    comparison_method = "point_to_point_fallback"
                                    benchmark_note = fallback_note or (
                                        "Benchmark XIRR unavailable; using point-to-point absolute return over holding period."
                                    )
                                    benchmark_comparison_status = "available"
                                else:
                                    benchmark_comparison_status = "xirr_unavailable"
                                    benchmark_note = (
                                        "The benchmark XIRR could not be solved from the available "
                                        "dates and levels."
                                    )
                            elif status == "levels_missing":
                                # Check if ONLY valuation date is missing (not cash flow dates)
                                missing_dates = result.get("missing_dates", [])
                                only_valuation_missing = (
                                    len(missing_dates) == 1 and missing_dates[0] == valuation_date
                                )
                                if only_valuation_missing:
                                    # Only valuation date missing - try point-to-point fallback
                                    fallback_return, fallback_note = try_point_to_point_fallback()
                                    if fallback_return is not None:
                                        benchmark_return = fallback_return
                                        benchmark_return_type = "absolute"
                                        comparison_method = "point_to_point_fallback"
                                        benchmark_note = fallback_note or (
                                            "Benchmark level for valuation date missing; using point-to-point absolute return over holding period."
                                        )
                                        benchmark_comparison_status = "available"
                                    else:
                                        benchmark_comparison_status = "levels_missing"
                                        benchmark_note = result.get("message")
                                else:
                                    # Cash flow dates are missing - cannot compute XIRR or fallback
                                    benchmark_comparison_status = "levels_missing"
                                    benchmark_note = result.get("message")
                            else:
                                benchmark_comparison_status = "levels_missing"
                                benchmark_note = result.get("message") or "Benchmark levels missing."

                            # Now determine final comparison status
                            if benchmark_comparison_status not in {"levels_missing", "xirr_unavailable", "folio_return_unavailable"}:
                                # benchmark_return is now available (either from XIRR or fallback)
                                if folio_comparison_return is None:
                                    benchmark_comparison_status = "folio_return_unavailable"
                                    benchmark_note = (
                                        "The folio return is unavailable, so a comparison cannot be "
                                        "shown."
                                    )
                                else:
                                    # Ensure return types match for valid comparison
                                    # XIRR (annualized) should only compare with XIRR
                                    # Absolute/period return should only compare with absolute/period return
                                    # When benchmark falls back to absolute return and holding period is very short,
                                    # also fall back folio to absolute for consistency
                                    holding_period = metrics.get("holding_period")
                                    short_holding = holding_period is not None and holding_period < 90
                                    benchmark_uses_fallback = (
                                        benchmark_return_type == "absolute"
                                        and comparison_method == "point_to_point_fallback"
                                    )

                                    # Treat absolute_approx same as absolute for comparison purposes
                                    folio_ret_type = folio_comparison_return_type
                                    if folio_ret_type == "absolute_approx":
                                        folio_ret_type = "absolute"

                                    if folio_ret_type == "xirr" and benchmark_return_type == "xirr":
                                        benchmark_comparison_status = "available"
                                    elif folio_ret_type == "absolute" and benchmark_return_type == "absolute":
                                        benchmark_comparison_status = "available"
                                    elif (
                                        folio_ret_type == "xirr"
                                        and benchmark_uses_fallback
                                        and short_holding
                                    ):
                                        # Benchmark fell back to absolute return due to missing valuation date
                                        # For very short holding periods, XIRR is unreliable anyway.
                                        # Fall back folio to absolute return for consistent comparison.
                                        folio_comparison_return = metrics["absolute_return"]
                                        folio_comparison_return_type = "absolute"
                                        benchmark_comparison_status = "available"
                                        benchmark_note = (
                                            "Short holding period; both folio and benchmark use period return."
                                        )
                                    else:
                                        # Mismatched return types - cannot compare
                                        benchmark_comparison_status = "return_type_mismatch"
                                        benchmark_note = (
                                            f"Folio return ({folio_comparison_return_type}) and benchmark return "
                                            f"({benchmark_return_type}) use different methodologies; comparison not shown."
                                        )

                                        if benchmark_comparison_status == "available":
                                            benchmark_difference = (
                                                float(folio_comparison_return) - float(benchmark_return)
                                            )
                                        # Calculate TRI return over the folio's exact holding period
                                        first_investment_date = metrics.get("first_investment_date")
                                        if first_investment_date is not None:
                                            tri_result = point_to_point_return_partial(
                                                levels,
                                                first_investment_date,
                                                valuation_date,
                                            )
                                            if tri_result.get("status") == "available":
                                                benchmark_tri_return = tri_result.get("return")
                                                if folio_comparison_return is not None and benchmark_tri_return is not None:
                                                    benchmark_tri_difference = round(float(folio_comparison_return) - float(benchmark_tri_return), 2)
                                                else:
                                                    benchmark_tri_return = None
                                                    benchmark_tri_difference = None
                                            else:
                                                benchmark_tri_return = None
                                                benchmark_tri_difference = None
                                        else:
                                            benchmark_tri_return = None
                                            benchmark_tri_difference = None

                    elif comparison_type == ComparisonType.BENCHMARK_REFERENCE_HOLDING_PERIOD:
                        # BENCHMARK_REFERENCE_HOLDING_PERIOD: Use benchmark return over holding period
                        # Has first_investment_date but no real return
                        if not levels:
                            benchmark_comparison_status = "levels_missing"
                            benchmark_note = f"No local benchmark levels are imported for {benchmark_name}."
                        else:
                            first_investment_date = metrics["first_investment_date"]
                            bench_return, bench_note = _get_benchmark_period_return(levels, first_investment_date, valuation_date, benchmark_key)
                            if bench_return is not None:
                                folio_comparison_return = bench_return
                                folio_comparison_return_type = "benchmark_holding"
                                benchmark_return = bench_return
                                benchmark_return_type = "benchmark_holding"
                                benchmark_comparison_status = "available"
                                benchmark_note = bench_note or f"Benchmark reference: return over holding period {first_investment_date} to {valuation_date}"
                                benchmark_difference = 0  # No folio return to compare
                            else:
                                # Fall back to 5-year average
                                bench_return, bench_note = _get_benchmark_average_return(levels, 5, valuation_date, benchmark_key)
                                if bench_return is not None:
                                    folio_comparison_return = bench_return
                                    folio_comparison_return_type = "benchmark_5y"
                                    benchmark_return = bench_return
                                    benchmark_return_type = "benchmark_5y"
                                    benchmark_comparison_status = "available"
                                    benchmark_note = bench_note or f"Benchmark 5-year average used (holding period data unavailable)"
                                    benchmark_difference = 0
                                else:
                                    benchmark_comparison_status = "levels_missing"
                                    benchmark_note = "Benchmark data unavailable for holding period."

                    elif comparison_type == ComparisonType.BENCHMARK_REFERENCE_5Y_AVERAGE:
                        # BENCHMARK_REFERENCE_5Y_AVERAGE: Use 5-year benchmark average
                        if not levels:
                            benchmark_comparison_status = "levels_missing"
                            benchmark_note = f"No local benchmark levels are imported for {benchmark_name}."
                        else:
                            bench_return, bench_note = _get_benchmark_average_return(levels, 5, valuation_date, benchmark_key)
                            if bench_return is not None:
                                folio_comparison_return = bench_return
                                folio_comparison_return_type = "benchmark_5y"
                                benchmark_return = bench_return
                                benchmark_return_type = "benchmark_5y"
                                benchmark_comparison_status = "available"
                                benchmark_note = bench_note or f"Benchmark 5-year average return used (no transaction history)"
                                benchmark_difference = 0
                            else:
                                benchmark_comparison_status = "levels_missing"
                                benchmark_note = "Benchmark data unavailable for 5-year average."

                    else:  # CANNOT_ASSESS
                        # No benchmark mapping, unsupported benchmark, missing TRI levels, etc.
                        # benchmark_comparison_status and benchmark_note already set by classification
                        pass

                    # For benchmark reference types, set comparison_method
                    if comparison_type in {ComparisonType.BENCHMARK_REFERENCE_HOLDING_PERIOD, ComparisonType.BENCHMARK_REFERENCE_5Y_AVERAGE}:
                        comparison_method = "benchmark_reference"

                    # For benchmark reference types, TRI difference is 0 (folio = benchmark)
                    if comparison_type in {ComparisonType.BENCHMARK_REFERENCE_HOLDING_PERIOD, ComparisonType.BENCHMARK_REFERENCE_5Y_AVERAGE}:
                        benchmark_tri_return = folio_comparison_return
                        benchmark_tri_difference = 0
                        # No TRI difference calculation needed for benchmark references

                    # Add benchmark note to notes if not available
                    if benchmark_note and benchmark_comparison_status != "available":
                        notes.append(benchmark_note)