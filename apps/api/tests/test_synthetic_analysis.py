"""Detailed analysis of synthetic dataset failures."""

import random
from datetime import date, timedelta
from decimal import Decimal
from typing import Any
from collections import Counter

from mfd_dashboard.calculations import (
    DatedAmount,
    SignedCashFlow,
    calculate_folio_metrics,
    classify_transaction,
    point_to_point_return,
    simulate_benchmark,
)
from mfd_dashboard.tri_coverage import check_tri_coverage, TriCoverageStatus
from mfd_dashboard.xirr import calculate_xirr_for_folio, XirrErrorCode, solve_xirr


# Copy the dataset generation from the synthetic test
import sys
sys.path.insert(0, r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\tests')
from test_synthetic_coverage import (
    generate_tri_levels,
    generate_transactions,
    build_synthetic_folios,
    run_calculation_pipeline,
)


def analyze_calculation_failures():
    """Deep dive into calculation_failed folios."""
    random.seed(42)
    
    folios = build_synthetic_folios()
    print(f"Total folios: {len(folios)}")
    
    results = run_calculation_pipeline(folios)
    
    # Group by actual status
    status_counts = Counter(r["actual_status"] for r in results)
    print("\nActual Status Distribution:")
    for status, count in sorted(status_counts.items()):
        print(f"  {status}: {count}")
    
    # Analyze calculation_failed
    calc_failed = [r for r in results if r["actual_status"] == "calculation_failed"]
    print(f"\n=== CALCULATION_FAILED ANALYSIS ({len(calc_failed)} folios) ===")
    
    for r in calc_failed:
        m = r["metrics"]
        print(f"\nFolio {r['folio_id']}: {r['scheme']}")
        print(f"  Period: {r['period']}")
        print(f"  TRI Scenario: {r['tri_scenario']}")
        print(f"  Mapping: {r['mapping_scenario']}")
        print(f"  Issue: {r['issue_scenario']}")
        print(f"  Total Invested: {r['total_invested']}")
        print(f"  Gross Invested: {m['gross_invested']}")
        print(f"  Net Invested: {m['net_invested']}")
        print(f"  XIRR: {m['xirr']}")
        print(f"  XIRR Error: {m['xirr_result']}")
        print(f"  XIRR Details: {m['xirr_details']}")
        print(f"  Valid Txns: {m['valid_transaction_count']}")
        print(f"  Missing Dates: {m['missing_date_count']}")
        print(f"  Missing Amounts: {m['missing_amount_count']}")
        print(f"  Unknown Count: {m['unknown_count']}")
        print(f"  Txn Counts: P={m['purchase_count']} SIP={m['sip_count']} SW_IN={m['switch_in_count']} SW_OUT={m['switch_out_count']} RED={m['redemption_count']}")
        print(f"  Cash Flows: {len(m['cash_flows'])}")
        for cf in m['cash_flows']:
            print(f"    {cf.flow_date} {cf.amount} {cf.kind}")
    
    # Group by issue scenario
    issue_counts = Counter(r["issue_scenario"] for r in calc_failed)
    print("\nCalculation failed by issue scenario:")
    for issue, count in issue_counts.most_common():
        print(f"  {issue}: {count}")
    
    # Group by tri scenario
    tri_counts = Counter(r["tri_scenario"] for r in calc_failed)
    print("\nCalculation failed by TRI scenario:")
    for tri, count in tri_counts.most_common():
        print(f"  {tri}: {count}")
    
    # Group by mapping scenario
    map_counts = Counter(r["mapping_scenario"] for r in calc_failed)
    print("\nCalculation failed by mapping scenario:")
    for map_scn, count in map_counts.most_common():
        print(f"  {map_scn}: {count}")
    
    # Group by period
    period_counts = Counter(r["period"] for r in calc_failed)
    print("\nCalculation failed by period:")
    for period, count in period_counts.most_common():
        print(f"  {period}: {count}")
    
    # Check XIRR failure reasons
    print("\n=== XIRR FAILURE REASONS ===")
    for r in calc_failed:
        m = r["metrics"]
        if m["xirr_result"]:
            print(f"  Folio {r['folio_id']}: {m['xirr_result']} - {m['xirr_details']}")


def analyze_mapping_needs_review():
    """Analyze mapping_needs_review folios."""
    random.seed(42)
    folios = build_synthetic_folios()
    results = run_calculation_pipeline(folios)
    
    needs_review = [r for r in results if r["actual_status"] == "mapping_needs_review"]
    print(f"\n=== MAPPING_NEEDS_REVIEW ANALYSIS ({len(needs_review)} folios) ===")
    
    for r in needs_review:
        print(f"  Folio {r['folio_id']}: {r['scheme']}, period={r['period']}, tri={r['tri_scenario']}, issue={r['issue_scenario']}")
    
    # Check if any should be reviewed
    by_tri = Counter(r["tri_scenario"] for r in needs_review)
    print("\nBy TRI scenario:")
    for tri, count in by_tri.most_common():
        print(f"  {tri}: {count}")
    
    by_issue = Counter(r["issue_scenario"] for r in needs_review)
    print("\nBy issue scenario:")
    for issue, count in by_issue.most_common():
        print(f"  {issue}: {count}")


def check_xirr_details():
    """Detailed XIRR analysis for a few folios."""
    random.seed(42)
    folios = build_synthetic_folios()
    
    print("\n=== DETAILED XIRR ANALYSIS ===")
    for i, folio in enumerate(folios[:10]):
        transactions = folio["transactions"]
        dated_transactions = [
            DatedAmount(flow_date=t.flow_date, amount=t.amount, kind=t.kind)
            for t in transactions
        ]
        aum = folio["aum"]
        valuation_date = folio["end_date"]
        
        metrics = calculate_folio_metrics(dated_transactions, current_value=aum, valuation_date=valuation_date)
        
        print(f"\nFolio {folio['folio_id']}: {folio['scheme']}")
        print(f"  Period: {folio['period']}, TRI: {folio['tri_scenario']}, Mapping: {folio['mapping_scenario']}, Issue: {folio['issue_scenario']}")
        print(f"  Valid Txns: {metrics['valid_transaction_count']}, Gross: {metrics['gross_invested']}, XIRR: {metrics['xirr']}")
        print(f"  XIRR Result: {metrics['xirr_result']}, Details: {metrics['xirr_details']}")
        print(f"  Cash Flows: {len(metrics['cash_flows'])}")
        for cf in metrics['cash_flows']:
            print(f"    {cf.flow_date} {cf.amount} {cf.kind}")
        
        # Try solve_xirr directly
        if folio["tri_scenario"] in {"complete", "partial"} and metrics["cash_flows"]:
            result = solve_xirr(metrics["cash_flows"], valuation_date=folio["end_date"])
            print(f"  solve_xirr: {result.error_code} = {result.value}")


if __name__ == "__main__":
    analyze_calculation_failures()
    analyze_mapping_needs_review()
    check_xirr_details()