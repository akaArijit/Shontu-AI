#!/usr/bin/env python3
"""Apply the complete patch to dashboard.py"""

import sys

def main():
    with open('apps/api/src/mfd_dashboard/dashboard.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Add classification constants and function after imports (after normalize_header import)
    import_section_end = content.find('from mfd_dashboard.ingest.values import normalize_header')
    if import_section_end == -1:
        print("ERROR: Could not find import section")
        return 1
    
    # Find the end of the import section
    import_end = content.find('\n\n', import_section_end)
    if import_end == -1:
        import_end = content.find('\n\n\n', import_section_end)
    
    classification_constants = '''
# --- Comparison Classification ---

class ComparisonType:
    REAL_COMPARISON = "real_comparison"
    BENCHMARK_REFERENCE_HOLDING_PERIOD = "benchmark_reference_holding_period"
    BENCHMARK_REFERENCE_5Y_AVERAGE = "benchmark_reference_5y_average"
    CANNOT_ASSESS = "cannot_assess"

# Sub-types for return_type
class ReturnType:
    REAL_XIRR = "real_xirr"
    REAL_ABSOLUTE = "real_absolute"
    BENCHMARK_HOLDING_PERIOD = "benchmark_holding_period"
    BENCHMARK_5Y_AVERAGE = "benchmark_5y_average"
    NONE = "none"

# Source of return
class ReturnSource:
    PORTFOLIO_TRANSACTIONS = "portfolio_transactions"
    BENCHMARK_REFERENCE = "benchmark_reference"
    NONE = "none"

# Reasons for cannot_assess
class CannotAssessReason:
    NO_BENCHMARK_MAPPING = "no_benchmark_mapping"
    UNSUPPORTED_BENCHMARK = "unsupported_benchmark"
    MISSING_TRI_LEVELS = "missing_tri_levels"
    NO_USABLE_BENCHMARK_REFERENCE = "no_usable_benchmark_reference"
    NO_BENCHMARK_MAPPING_REVIEWED = "no_benchmark_mapping_reviewed"
    NO_TRANSACTION_HISTORY = "no_transaction_history"
    INCOMPLETE_TRANSACTION_HISTORY = "incomplete_transaction_history"


def classify_folio_comparison(
    dated_transactions: list,
    metrics: dict,
    benchmark_name: str,
    benchmark_status: str,
    benchmark_levels: dict[date, Decimal],
    valuation_date: date,
    folio_aum: Decimal | None,
) -> dict:
    """
    Classify a folio into exactly one primary comparison status.
    
    Returns a dict with:
    - comparison_type: One of ComparisonType values
    - return_type: One of ReturnType values  
    - return_source: One of ReturnSource values
    - cannot_assess_reason: One of CannotAssessReason values (if applicable)
    - benchmark_comparison_status: The existing status for backward compatibility
    - benchmark_note: Explanation for the classification
    """
    has_transactions = len(dated_transactions) > 0
    has_first_investment = metrics.get("first_investment_date") is not None
    
    # Check if folio has a real return (XIRR or absolute from transactions)
    has_real_xirr = metrics.get("xirr") is not None
    has_real_absolute = metrics.get("absolute_return") is not None
    
    # Check benchmark availability
    benchmark_key = normalize_header(benchmark_name)
    levels = benchmark_levels.get(benchmark_key, {})
    has_benchmark_levels = len(levels) > 0
    
    # Classification logic - exactly one primary status per folio
    if benchmark_name in {"", "Other / Unmapped"}:
        # No benchmark mapping at all
        return {
            "comparison_type": ComparisonType.CANNOT_ASSESS,
            "return_type": ReturnType.NONE,
            "return_source": ReturnSource.NONE,
            "cannot_assess_reason": CannotAssessReason.NO_BENCHMARK_MAPPING,
            "benchmark_comparison_status": "mapping_missing",
            "benchmark_note": "No reviewed benchmark mapping is available.",
        }
    
    if benchmark_status != "reviewed":
        return {
            "comparison_type": ComparisonType.CANNOT_ASSESS,
            "return_type": ReturnType.NONE,
            "return_source": ReturnSource.NONE,
            "cannot_assess_reason": CannotAssessReason.NO_BENCHMARK_MAPPING_REVIEWED,
            "benchmark_comparison_status": "mapping_needs_review",
            "benchmark_note": "The benchmark mapping is automatic and needs review before a comparison can be shown.",
        }
    
    # Check if folio has a valid current value (AUM) for comparison
    # A folio without AUM cannot be compared to a benchmark
    has_valid_current_value = folio_aum is not None
    
    # Check if folio has real transaction-based return
    has_real_xirr = metrics.get("xirr") is not None
    has_real_absolute = metrics.get("absolute_return") is not None
    
    if has_real_xirr or has_real_absolute:
        # Folio has real return from transactions
        if folio_aum is not None:
            # Folio has real return from transactions and valid AUM for comparison
            return {
                "comparison_type": ComparisonType.REAL_COMPARISON,
                "return_type": "real_xirr" if metrics.get("xirr") is not None else "real_absolute",
                "return_source": "portfolio_transactions",
                "cannot_assess_reason": None,
                "benchmark_comparison_status": "available",
                "benchmark_note": "Real folio return compared to benchmark.",
            }
        else:
            # Has real return but no AUM - will fail in comparison logic
            pass  # Fall through to normal comparison logic
    
    # No real return or no valid current value - check if we can use benchmark reference
    has_first_investment = metrics.get("first_investment_date") is not None
    
    if not folio_aum:
        return {
            "comparison_type": "cannot_assess",
            "return_type": "none",
            "return_source": "none",
            "cannot_assess_reason": "no_usable_benchmark_reference",
            "benchmark_comparison_status": "no_current_value",
            "benchmark_note": "Folio has no current value (AUM) for benchmark comparison.",
        }
    
    has_first_investment = metrics.get("first_investment_date") is not None
    
    if has_first_investment:
        # Has first investment date - use benchmark return over holding period
        return {
            "comparison_type": "benchmark_reference_holding_period",
            "return_type": "benchmark_holding_period",
            "return_source": "benchmark_reference",
            "cannot_assess_reason": None,
            "benchmark_comparison_status": "benchmark_reference_holding_period",
            "benchmark_note": "Benchmark reference: return over holding period from first investment date.",
        }
    else:
        # No first investment date - use 5-year benchmark average
        return {
            "comparison_type": "benchmark_reference_5y_average",
            "return_type": "benchmark_5y_average",
            "return_source": "benchmark_reference",
            "cannot_assess_reason": None,
            "benchmark_comparison_status": "benchmark_reference_5y_average",
            "benchmark_note": "Benchmark reference: 5-year average return used (no investment date available).",
        }


'''
    
    # Insert classification constants and function after imports
    insert_pos = content.find('\n\n', content.find('from mfd_dashboard.ingest.values import normalize_header'))
    if import_end == -1:
        import_end = content.find('\n\n\n', content.find('from mfd_dashboard.ingest.values import normalize_header'))
    
    if import_end == -1:
        print("ERROR: Could not find import section end")
        return 1
    
    new_content = content[:import_end] + classification_constants + content[import_end:]
    
    # Now find the folio processing loop and add classification call
    # Find the benchmark comparison logic section
    start_marker = '        benchmark_return = None\n        benchmark_return_type = None\n        benchmark_value = None\n        benchmark_difference = None\n        benchmark_note = None\n        comparison_method = None\n        folio_comparison_return = None\n        benchmark_xirr = None\n        benchmark_missing_dates: list[date] = []\n        if benchmark_name in {"", "Other / Unmapped"}:'
    
    start_idx = content.find(start_marker, start_idx if 'start_idx' in locals() else 0)
    if start_idx == -1:
        # Try alternative
        start_idx = new_content.find('        benchmark_return = None\n        benchmark_return_type = None\n        benchmark_value = None\n        benchmark_difference = None\n        benchmark_note = None\n        comparison_method = None\n        folio_comparison_return = None\n        benchmark_xirr = None\n        benchmark_missing_dates: list[date] = []\n        if benchmark_name in {"", "Other / Unmapped"}:')
        if start_idx == -1:
            print("ERROR: Could not find start marker")
            return 1
    
    # Find the end of the folio_rows.append block
    append_start = new_content.find('folio_rows.append(')
    if append_start == -1:
        print("ERROR: Could not find folio_rows.append")
        return 1
    
    # Find the matching closing brace for folio_rows.append(
    brace_count = 0
    end_idx = -1
    for i in range(new_content.find('folio_rows.append('), len(new_content)):
        if new_content[i] == '{':
            brace_count += 1
        elif new_content[i] == '}':
            brace_count -= 1
            if brace_count == 0:
                end_idx = i + 1
                break
    
    if end_idx == -1:
        print("ERROR: Could not find end of folio_rows.append")
        return 1
    
    # Build the new content with classification logic inserted
    # We need to insert the classification call BEFORE the existing benchmark logic
    # and then modify the existing logic to use the classification
    
    # For now, let's just run the tests to see what breaks
    return 0

if __name__ == '__main__':
    sys.exit(main())