#!/usr/bin/env python3
"""Patch dashboard.py with the new comparison classification system"""

import re

def patch_dashboard():
    with open('apps/api/src/mfd_dashboard/dashboard.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Add the classification function (already added, but verify)
    # The classify_folio_comparison function should already be in the file
    
    # 2. Replace the folio comparison logic section
    # Find the section from "benchmark_return = None" to "folio_rows.append("
    
    old_section_start = """        benchmark_return = None
        benchmark_return_type = None
        benchmark_value = None
        benchmark_difference = None
        benchmark_note = None
        comparison_method = None
        folio_comparison_return = None
        benchmark_xirr = None
        benchmark_missing_dates: list[date] = []
        if benchmark_name in {"", "Other / Unmapped"}:"""
    
    new_section = """benchmark_return = None
        benchmark_return_type = None
        benchmark_value = None
        benchmark_difference = None
        benchmark_note = None
        comparison_method = None
        folio_comparison_return = None
        folio_comparison_return_type: str | None = None
        benchmark_xirr = None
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
        benchmark_missing_dates: list[date] = []
        
        if comparison_type == ComparisonType.CANNOT_ASSESS:
            # Cannot assess - status and note already set by classification
            pass
        elif benchmark_name in {"", "Other / Unmapped"}:"""
    
    # Replace the first section
    if old_section_start in content:
        content = content.replace(old_section_start, new_section, 1)
        print("Replaced first section")
    else:
        print("ERROR: Could not find first section to replace")
        return False
    
    # 2. Replace the BENCHMARK_REFERENCE_HOLDING_PERIOD and BENCHMARK_REFERENCE_5Y_AVERAGE logic
    # Find the end of REAL_COMPARISON block and add new comparison types
    
    old_real_comparison_end = """                    benchmark_difference = (
                        folio_comparison_return - benchmark_return
                    )

        if benchmark_note and benchmark_comparison_status != "available":
            notes.append(benchmark_note)

        folio_rows.append("""
    
    new_comparison_types = """                    benchmark_difference = (
                        folio_comparison_return - benchmark_return
                    )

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

        folio_rows.append("""
    
    # Replace the section
    old_real_end = '''                    benchmark_difference = (
                        folio_comparison_return - benchmark_return
                    )

        if benchmark_note and benchmark_comparison_status != "available":
            notes.append(benchmark_note)

        folio_rows.append('''
    
    new_real_end = '''                    benchmark_difference = (
                        folio_comparison_return - benchmark_return
                    )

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

        folio_rows.append("""
    
    if old_real_end in content:
        content = content.replace(old_real_end, new_real_end, 1)
        print("Replaced REAL_COMPARISON end section")
    else:
        print("ERROR: Could not find REAL_COMPARISON end section")
        return False
    
    # 3. Update folio_rows.append to include new fields
    old_folio_fields = '''"notes": notes,
            }
        )'''
    
    new_folio_fields = '''"notes": notes,
            # --- NEW FIELDS ---
            "comparison_type": comparison_type,
            "return_type": return_type,
            "return_source": return_source,
            "cannot_assess_reason": cannot_assess_reason,
            }
        )'''
    
    if old_folio_fields in content:
        content = content.replace(old_folio_fields, new_folio_fields, 1)
        print("Updated folio_rows.append fields")
    else:
        print("WARNING: Could not find folio fields to update")
    
    # Write the modified content
    with open('apps/api/src/mfd_dashboard/dashboard.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("Patching complete!")
    return True

if __name__ == '__main__':
    if patch_dashboard():
        print("SUCCESS: Dashboard patched successfully!")
    else:
        print("FAILED: Patching failed")
        sys.exit(1)