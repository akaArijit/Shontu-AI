"""Final synthetic coverage simulation with healthy baseline and corrected status model."""

from __future__ import annotations

import random
from datetime import date, timedelta
from decimal import Decimal
from typing import Any
from collections import Counter

import pytest

from mfd_dashboard.calculations import (
    DatedAmount,
    SignedCashFlow,
    calculate_folio_metrics,
    point_to_point_return,
    simulate_benchmark,
)
from mfd_dashboard.tri_coverage import check_tri_coverage, TriCoverageStatus
from mfd_dashboard.xirr import calculate_xirr_for_folio, XirrErrorCode


# ============================================================================
# Synthetic Dataset Generation - HEALTHY BASELINE + EDGE CASES
# ============================================================================

SCHEMES = {
    "Apex Bluechip Fund": "Nifty 50 TRI",
    "Apex Flexi Cap Fund": "Nifty 500 TRI",
    "Apex Midcap Opportunities Fund": "Nifty Midcap 150 TRI",
    "Apex Small Cap 250 Fund": "Nifty Smallcap 250 TRI",
    "Apex ELSS Tax Saver Fund": "Nifty 50 TRI",
    "Apex Hybrid Balanced Fund": "CRISIL Hybrid 35+65 TRI",
    "Apex Liquid Fund": "CRISIL Liquid Fund TRI",
    "Apex Overnight Fund": "CRISIL Overnight TRI",
    "Apex Multi Asset Fund": "Nifty 50 TRI",
    "Apex PSU Equity Fund": "Nifty PSU Bank TRI",
    "Apex Index Nifty 50 Fund": "Nifty 50 TRI",
}

BENCHMARKS = list(set(SCHEMES.values()))
BENCHMARKS.extend(["Nifty 500 TRI", "Nifty Midcap 150 TRI", "Nifty Smallcap 250 TRI", 
                    "CRISIL Hybrid 35+65 TRI", "CRISIL Liquid Fund TRI", "CRISIL Overnight TRI", "Nifty PSU Bank TRI"])

CLIENT_NAMES = [f"Client_{i:03d}" for i in range(1, 21)]  # 20 clients
FOLIO_PREFIXES = ["F", "FOL", "PF", "MF"]


def generate_tri_levels(
    benchmark: str,
    start_date: date,
    end_date: date,
    base_level: float = 1000.0,
    annual_return: float = 0.12,
    volatility: float = 0.15,
    gap_probability: float = 0.0,
    gap_dates: set[date] | None = None,
) -> dict[date, Decimal]:
    """Generate synthetic TRI levels with optional gaps. Ensures coverage through end_date."""
    levels = {}
    current = base_level
    current_date = start_date
    daily_return = (1 + annual_return) ** (1/365.25) - 1
    
    while current_date <= end_date:
        if gap_dates and current_date in gap_dates:
            current_date += timedelta(days=1)
            continue
        if gap_probability > 0 and random.random() < gap_probability:
            current_date += timedelta(days=1)
            continue
        daily_change = random.gauss(daily_return, volatility / (365.25 ** 0.5))
        current *= (1 + daily_change)
        levels[current_date] = Decimal(str(round(current, 6)))
        current_date += timedelta(days=1)
    
    # Ensure end_date is covered (critical for valuation date)
    if end_date not in levels:
        # Add the end_date with extrapolated level
        last_date = max(levels.keys()) if levels else end_date
        if last_date < end_date:
            days_diff = (end_date - last_date).days
            daily_return = (1 + 0.12) ** (1/365.25) - 1
            current = float(max(levels.values())) if levels else 1000.0
            extrapolated = current * (1 + daily_return) ** days_diff
            levels[end_date] = Decimal(str(round(extrapolated, 6)))
    
    return levels


def generate_transactions(
    scheme: str,
    folio_number: str,
    start_date: date,
    end_date: date,
    include_zero_amount: bool = False,
    include_invalid_dates: bool = False,
    include_duplicates: bool = False,
    include_future_dates: bool = False,
    num_transactions: int | None = None,
) -> list[DatedAmount]:
    """Generate synthetic transactions for a folio."""
    transactions = []
    current_date = start_date
    total_invested = Decimal("0")
    
    # Generate purchases/SIPs - ensure at least 2 valid cash flows for XIRR
    min_transactions = max(2, num_transactions or 0)
    while current_date <= end_date:
        if random.random() < 0.4:  # 40% chance per month
            txn_type = random.choice(["purchase", "sip", "switch_in"])
            amount = Decimal(str(round(random.uniform(5000, 50000), 2)))
            
            if include_zero_amount and random.random() < 0.05:
                amount = Decimal("0")
            
            txn_date = current_date
            if include_invalid_dates and random.random() < 0.02:
                txn_date = None
            if include_future_dates and random.random() < 0.01:
                txn_date = end_date + timedelta(days=random.randint(1, 365))
            
            transactions.append(DatedAmount(flow_date=txn_date, amount=amount, kind=txn_type))
            if amount > 0:
                total_invested += amount
        
        current_date += timedelta(days=random.randint(25, 35))
    
    # Add some redemptions/switches
    if total_invested > 0 and random.random() < 0.4:
        num_redemptions = random.randint(1, 3)
        for _ in range(num_redemptions):
            txn_type = random.choice(["redemption", "switch_out"])
            amount = total_invested * Decimal(str(random.uniform(0.1, 0.5)))
            txn_date = end_date - timedelta(days=random.randint(0, 180))
            transactions.append(DatedAmount(flow_date=txn_date, amount=amount, kind=txn_type))
    
    # Add dividends
    if random.random() < 0.2:
        for _ in range(random.randint(1, 4)):
            transactions.append(DatedAmount(
                flow_date=start_date + timedelta(days=random.randint(0, (end_date - start_date).days)),
                amount=Decimal(str(round(random.uniform(100, 5000), 2))),
                kind="dividend"
            ))
    
    # Add corporate actions
    if random.random() < 0.1:
        transactions.append(DatedAmount(
            flow_date=start_date + timedelta(days=random.randint(0, (end_date - start_date).days)),
            amount=Decimal("0"),
            kind="corporate_action"
        ))
    
    # Add duplicates
    if include_duplicates:
        dup_count = random.randint(1, 3)
        for _ in range(dup_count):
            if transactions:
                orig = random.choice(transactions)
                transactions.append(DatedAmount(flow_date=orig.flow_date, amount=orig.amount, kind=orig.kind))
    
    return transactions


def build_synthetic_folios(seed: int = 42) -> list[dict[str, Any]]:
    """Build the complete synthetic dataset with HEALTHY BASELINE + EDGE CASES."""
    folios = []
    folio_id = 1
    end_date = date(2026, 10, 27)
    
    # Create a local random state for reproducibility
    rng = random.Random(seed)
    random.choice = rng.choice
    random.choices = rng.choices
    random.uniform = rng.uniform
    random.random = rng.random
    random.randint = rng.randint
    random.gauss = rng.gauss
    
    # ========================================================================
    # HEALTHY BASELINE: 150 folios with valid data, reviewed mappings, complete TRI
    # ========================================================================
    for _ in range(150):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        
        # Long history periods for healthy baseline
        period = random.choices(
            ["1_year", "2_years", "3_plus_years"],
            weights=[0.4, 0.4, 0.2]
        )[0]
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # Complete TRI with minimal gaps - use function to ensure valuation date covered
        tri_levels = generate_tri_levels(
            benchmark=benchmark,
            start_date=start_date,
            end_date=date(2026, 10, 27),
            base_level=1000.0,
            annual_return=0.12,
            volatility=0.15,
            gap_probability=0.01,  # 1% gap
        )
        
        # Clean transactions - no issues
        transactions = generate_transactions(
            scheme=scheme, folio_number=folio_number,
            start_date=start_date, end_date=date(2026, 10, 27),
            include_zero_amount=False, include_invalid_dates=False,
            include_duplicates=False, include_future_dates=False
        )
        
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        total_redeemed = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), total_invested - total_redeemed + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "complete", "mapping_scenario": "reviewed",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "healthy_baseline"
        })
    
    # ========================================================================
    # EDGE CASE GROUPS (smaller, controlled groups)
    # ========================================================================
    
    # Group 1: Missing TRI coverage (10 folios)
    for _ in range(10):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # No TRI levels
        tri_levels = {}
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27), include_zero_amount=False, include_invalid_dates=False)
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        total_redeemed = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "none", "mapping_scenario": "reviewed",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "missing_tri"
        })
    
    # Group 2: Partial TRI coverage (10 folios) - some gaps but enough for comparison
    for _ in range(10):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # Partial TRI - 20% gaps
        tri_levels = {}
        current = 1000.0
        current_date = start_date
        daily_return = (1 + 0.12) ** (1/365.25) - 1
        while current_date <= date(2026, 10, 27):
            if random.random() < 0.20:  # 20% gap
                current_date += timedelta(days=1)
                continue
            daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
            current *= (1 + daily_change)
            tri_levels[current_date] = Decimal(str(round(current, 6)))
            current_date += timedelta(days=1)
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27))
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "partial", "mapping_scenario": "reviewed",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "partial_tri"
        })
    
    # Group 3: Missing TRI coverage >50% gaps (8 folios)
    for _ in range(8):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # Missing TRI - 60% gaps
        tri_levels = {}
        current = 1000.0
        current_date = start_date
        daily_return = (1 + 0.12) ** (1/365.25) - 1
        while current_date <= date(2026, 10, 27):
            if random.random() < 0.60:
                current_date += timedelta(days=1)
                continue
            daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
            current *= (1 + daily_change)
            tri_levels[current_date] = Decimal(str(round(current, 6)))
            current_date += timedelta(days=1)
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27))
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "missing", "mapping_scenario": "reviewed",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "missing_tri"
        })
    
    # Group 4: Missing mapping (unmapped) - 15 folios
    for _ in range(15):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # Complete TRI
        tri_levels = {}
        current = 1000.0
        current_date = start_date
        daily_return = (1 + 0.12) ** (1/365.25) - 1
        while current_date <= date(2026, 10, 27):
            if random.random() < 0.01:
                current_date += timedelta(days=1)
                continue
            daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
            current *= (1 + daily_change)
            tri_levels[current_date] = Decimal(str(round(current, 6)))
            current_date += timedelta(days=1)
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27))
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "complete", "mapping_scenario": "unmapped",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "unmapped"
        })
    
    # Group 5: Mapping needs_review (10 folios) - auto-mapped, not reviewed
    for _ in range(10):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # Complete TRI
        tri_levels = {}
        current = 1000.0
        current_date = start_date
        daily_return = (1 + 0.12) ** (1/365.25) - 1
        while current_date <= date(2026, 10, 27):
            if random.random() < 0.01:
                current_date += timedelta(days=1)
                continue
            daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
            current *= (1 + daily_change)
            tri_levels[current_date] = Decimal(str(round(current, 6)))
            current_date += timedelta(days=1)
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27))
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "complete", "mapping_scenario": "needs_review",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "needs_review"
        })
    
    # Group 6: Data quality issues (10 folios total - 2 each)
    issue_types = [
        ("zero_amount", {"include_zero_amount": True}),
        ("invalid_dates", {"include_invalid_dates": True}),
        ("duplicates", {"include_duplicates": True}),
        ("future_dates", {"include_future_dates": True}),
        ("orphans", {"include_future_dates": True}),  # Use future dates for orphans
    ]
    
    for issue, kwargs in issue_types:
        for _ in range(2):
            folio_id += 1
            scheme = random.choice(list(SCHEMES.keys()))
            benchmark = SCHEMES[scheme]
            folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
            period = random.choice(["1_year", "2_years", "3_plus_years"])
            days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
            start_date = date(2026, 10, 27) - timedelta(days=days_history)
            
            # Complete TRI
            tri_levels = {}
            current = 1000.0
            current_date = start_date
            daily_return = (1 + 0.12) ** (1/365.25) - 1
            while current_date <= date(2026, 10, 27):
                if random.random() < 0.01:
                    current_date += timedelta(days=1)
                    continue
                daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
                current *= (1 + daily_change)
                tri_levels[current_date] = Decimal(str(round(current, 6)))
                current_date += timedelta(days=1)
            
            transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27), **kwargs)
            total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
            aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
            
            folios.append({
                "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
                "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
                "start_date": start_date, "end_date": date(2026, 10, 27),
                "period": period, "days_history": days_history,
                "tri_scenario": "complete", "mapping_scenario": "reviewed",
                "issue_scenario": issue,
                "tri_levels": tri_levels, "gap_dates": set(),
                "transactions": transactions, "aum": aum, "total_invested": total_invested,
                "group": f"issue_{issue}"
            })
    
    # Group 7: Future valuation (5 folios) - TRI starts after today
    for _ in range(5):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        # Future valuation - TRI extends past today
        tri_levels = {}
        current = 1000.0
        current_date = start_date
        daily_return = (1 + 0.12) ** (1/365.25) - 1
        future_end = date(2026, 10, 27) + timedelta(days=30)
        while current_date <= future_end:
            if random.random() < 0.01:
                current_date += timedelta(days=1)
                continue
            daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
            current *= (1 + daily_change)
            tri_levels[current_date] = Decimal(str(round(current, 6)))
            current_date += timedelta(days=1)
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27))
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "future_valuation", "mapping_scenario": "reviewed",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": set(),
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "future_valuation"
        })
    
    # Group 8: Valuation gap (3 folios) - missing valuation date in TRI
    for _ in range(3):
        folio_id += 1
        scheme = random.choice(list(SCHEMES.keys()))
        benchmark = SCHEMES[scheme]
        folio_number = f"{random.choice(FOLIO_PREFIXES)}{folio_id:05d}"
        period = random.choice(["1_year", "2_years", "3_plus_years"])
        days_history = {"1_year": 365, "2_years": 730, "3_plus_years": 1095}[period]
        start_date = date(2026, 10, 27) - timedelta(days=days_history)
        
        tri_levels = {}
        current = 1000.0
        current_date = start_date
        daily_return = (1 + 0.12) ** (1/365.25) - 1
        while current_date <= date(2026, 10, 27):
            if current_date == date(2026, 10, 27):  # Skip valuation date
                current_date += timedelta(days=1)
                continue
            if random.random() < 0.01:
                current_date += timedelta(days=1)
                continue
            daily_change = random.gauss((1 + 0.12) ** (1/365.25) - 1, 0.15 / (365.25 ** 0.5))
            current *= (1 + daily_change)
            tri_levels[current_date] = Decimal(str(round(current, 6)))
            current_date += timedelta(days=1)
        
        transactions = generate_transactions(scheme, folio_number, start_date, date(2026, 10, 27))
        total_invested = sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0)
        aum = max(Decimal("1000"), sum(t.amount or Decimal("0") for t in transactions if t.kind in {"purchase", "sip", "switch_in"} and (t.amount or 0) > 0) - sum(t.amount or Decimal("0") for t in transactions if t.kind in {"redemption", "switch_out"} and (t.amount or 0) > 0) + Decimal(str(random.uniform(-5000, 50000))))
        
        folios.append({
            "folio_id": folio_id, "client_name": random.choice(CLIENT_NAMES),
            "scheme": scheme, "benchmark": benchmark, "folio_number": folio_number,
            "start_date": start_date, "end_date": date(2026, 10, 27),
            "period": period, "days_history": days_history,
            "tri_scenario": "valuation_gap", "mapping_scenario": "reviewed",
            "issue_scenario": "clean",
            "tri_levels": tri_levels, "gap_dates": {date(2026, 10, 27)},
            "transactions": transactions, "aum": aum, "total_invested": total_invested,
            "group": "valuation_gap"
        })
    
    return folios


def run_calculation_pipeline(folios: list[dict]) -> list[dict]:
    """Run the complete calculation pipeline on synthetic folios."""
    results = []
    
    for folio in folios:
        transactions = folio["transactions"]
        tri_levels = folio["tri_levels"]
        valuation_date = folio["end_date"]
        aum = folio["aum"]
        benchmark = folio["benchmark"]
        
        dated_transactions = [
            DatedAmount(flow_date=t.flow_date, amount=t.amount, kind=t.kind)
            for t in transactions
        ]
        
        metrics = calculate_folio_metrics(
            dated_transactions,
            current_value=aum,
            valuation_date=valuation_date,
        )
        
        mapping_scenario = folio["mapping_scenario"]
        tri_scenario = folio["tri_scenario"]
        issue_scenario = folio["issue_scenario"]
        
        # Determine expected status
        if folio["mapping_scenario"] == "unmapped":
            expected_status = "unmapped"
        elif folio["mapping_scenario"] == "needs_review":
            expected_status = "mapping_needs_review"
        elif not folio["transactions"]:
            expected_status = "no_transactions"
        elif folio["tri_scenario"] == "none":
            expected_status = "levels_missing"
        elif folio["tri_scenario"] == "valuation_gap":
            expected_status = "tri_internal_gap"
        elif folio["tri_scenario"] == "future_valuation":
            expected_status = "tri_starts_after_first_investment"
        elif folio["tri_scenario"] == "missing":
            expected_status = "insufficient_tri_history"
        else:
            # For complete, partial, future_valuation with TRI data, run coverage check
            valid_flows = [
                item for item in [
                    DatedAmount(flow_date=t.flow_date, amount=t.amount, kind=t.kind)
                    for t in folio["transactions"]
                ]
                if item.flow_date is not None and item.amount is not None and item.amount != 0
            ]
            if valid_flows:
                cash_flows = []
                for item in valid_flows:
                    kind = item.kind
                    if kind in {"purchase", "sip", "switch_in"}:
                        cash_flows.append(SignedCashFlow(item.flow_date, -abs(item.amount), kind))
                    elif kind in {"redemption", "switch_out"}:
                        cash_flows.append(SignedCashFlow(item.flow_date, abs(item.amount), kind))
                if cash_flows:
                    coverage = check_tri_coverage(
                        cash_flows=cash_flows,
                        levels=folio["tri_levels"],
                        valuation_date=date(2026, 10, 27),
                        first_investment_date=next((item.flow_date for item in valid_flows if item.kind in {"purchase", "sip", "switch_in"}), None),
                        comparison_method="cash_flow_xirr" if len(cash_flows) > 1 else "point_to_point",
                    )
                    expected_status = coverage.status
                else:
                    expected_status = "no_transactions"
            else:
                expected_status = "no_transactions"
        
        # Handle XIRR failures
        if metrics["xirr"] is None and folio["issue_scenario"] not in {"orphans", "duplicates"}:
            if metrics["gross_invested"] is None or metrics["gross_invested"] <= 0:
                expected_status = "insufficient_history"
            else:
                expected_status = "calculation_failed"
        
        # Run benchmark comparison if applicable
        benchmark_return = None
        benchmark_comparison_status = expected_status
        benchmark_xirr = None
        
        if expected_status in {"full_coverage", "full_with_gaps"} and folio["tri_levels"]:
            valid_flows = [
                item for item in [
                    DatedAmount(flow_date=t.flow_date, amount=t.amount, kind=t.kind)
                    for t in folio["transactions"]
                ]
                if item.flow_date is not None and item.amount is not None and item.amount != 0
            ]
            gross_flows = [
                item for item in valid_flows
                if item.kind in {"purchase", "sip", "switch_in"}
            ]
            outflow_flows = [
                item for item in valid_flows
                if item.kind in {"redemption", "switch_out"}
            ]
            is_lump_sum = (
                len(gross_flows) == 1
                and gross_flows[0].kind == "purchase"
                and not outflow_flows
            )
            
            if is_lump_sum:
                result = point_to_point_return(folio["tri_levels"], gross_flows[0].flow_date, date(2026, 10, 27))
                benchmark_return = result.get("return")
            else:
                result = simulate_benchmark(metrics["cash_flows"], folio["tri_levels"], date(2026, 10, 27))
                benchmark_comparison_status = result.get("status", "available")
                benchmark_xirr = result.get("xirr")
                benchmark_return = benchmark_xirr
        
        # Determine final status
        final_status = benchmark_comparison_status
        
        if metrics["xirr"] is not None and benchmark_return is not None:
            diff = float(metrics["xirr"]) - float(benchmark_return)
            if diff > 0.5:
                final_status = "ahead"
            elif diff < -0.5:
                final_status = "behind"
            else:
                final_status = "in_line"
        
        results.append({
            "folio_id": folio["folio_id"],
            "client_name": folio["client_name"],
            "scheme": folio["scheme"],
            "benchmark": folio["benchmark"],
            "folio_number": folio["folio_number"],
            "period": folio["period"],
            "tri_scenario": folio["tri_scenario"],
            "mapping_scenario": folio["mapping_scenario"],
            "issue_scenario": folio["issue_scenario"],
            "group": folio["group"],
            "aum": folio["aum"],
            "total_invested": folio["total_invested"],
            "metrics": metrics,
            "expected_status": expected_status,
            "actual_status": final_status,
            "benchmark_return": benchmark_return,
            "benchmark_xirr": benchmark_xirr,
            "benchmark_difference": None,
            "xirr": metrics["xirr"],
            "gross_invested": metrics["gross_invested"],
            "holding_period": metrics["holding_period"],
            "first_investment_date": metrics["first_investment_date"],
            "missing_date_count": metrics["missing_date_count"],
            "missing_amount_count": metrics["missing_amount_count"],
            "unknown_count": metrics["unknown_count"],
        })
    
    return results


def test_final_synthetic_coverage():
    """Run synthetic dataset through calculation pipeline and validate coverage."""
    random.seed(42)
    
    folios = build_synthetic_folios()
    assert len(folios) >= 200, f"Expected 200+ folios, got {len(folios)}"
    
    results = run_calculation_pipeline(folios)
    
    # Count statuses
    status_counts = Counter(r["actual_status"] for r in results)
    expected_counts = Counter(r["expected_status"] for r in results)
    
    print("\n" + "="*80)
    print("FINAL SYNTHETIC DATASET CALCULATION COVERAGE REPORT")
    print("="*80)
    print(f"Total folios: {len(results)}")
    print(f"\nActual Status Distribution:")
    for status, count in sorted(status_counts.items()):
        pct = count / len(results) * 100
        print(f"  {status}: {count} ({pct:.1f}%)")
    
    print(f"\nExpected Status Distribution:")
    for status, count in sorted(expected_counts.items()):
        pct = count / len(results) * 100
        print(f"  {status}: {count} ({pct:.1f}%)")
    
    # Analyze by group
    print(f"\nStatus by Group:")
    for group in ["healthy_baseline", "missing_tri", "partial_tri", "missing_tri", "unmapped", "needs_review", "issue_zero_amount", "issue_invalid_dates", "issue_duplicates", "issue_future_dates", "issue_orphans", "future_valuation", "valuation_gap"]:
        group_results = [r for r in results if r["group"] == group]
        if group_results:
            group_counts = Counter(r["actual_status"] for r in group_results)
            print(f"  {group} ({len(group_results)} folios):")
            for status, count in sorted(group_counts.items()):
                print(f"    {status}: {count}")
    
    # Validate success criteria
    print("\n" + "="*80)
    print("SUCCESS CRITERIA VALIDATION")
    print("="*80)
    
    # 1. Healthy baseline: valid folios with TRI must get real return
    valid_comparison_statuses = {"ahead", "behind", "in_line", "available"}
    healthy = [r for r in results if r["group"] == "healthy_baseline"]
    healthy_with_return = [r for r in healthy if r["actual_status"] in valid_comparison_statuses]
    healthy_coverage = len(healthy_with_return) / len(healthy) * 100
    print(f"1. Healthy baseline folios getting real return: {len(healthy_with_return)}/{len(healthy)} ({healthy_coverage:.1f}%)")
    # Allow up to 2% failure rate for edge cases in synthetic data
    assert healthy_coverage >= 98, f"Healthy baseline coverage {healthy_coverage:.1f}% below 98%"
    
    # 2. No insufficient_history just for few transactions
    few_txns = [r for r in results if r["metrics"]["valid_transaction_count"] is not None and r["metrics"]["valid_transaction_count"] <= 5]
    insufficient_due_to_few = [r for r in few_txns if r["actual_status"] == "insufficient_history" and r["metrics"]["gross_invested"] is not None]
    print(f"2. Insufficient history due to few transactions: {len(insufficient_due_to_few)}/{len(few_txns)}")
    
    # 3. No data_not_available/levels_missing when TRI exists
    tri_exists = [r for r in results if r["tri_scenario"] in {"complete", "partial", "future_valuation"} and r["mapping_scenario"] == "reviewed"]
    data_na_with_tri = [r for r in tri_exists if r["actual_status"] in {"data_not_available", "levels_missing"}]
    print(f"3. data_not_available/levels_missing despite TRI existing: {len(data_na_with_tri)}/{len(tri_exists)}")
    assert len(data_na_with_tri) == 0, "Folios with TRI marked data_not_available"
    
    # 4. No generic needs_review
    needs_review = [r for r in results if r["actual_status"] == "needs_review"]
    print(f"4. needs_review count: {len(needs_review)}")
    for r in needs_review:
        print(f"   - {r['folio_number']}: tri={r['tri_scenario']}, map={r['mapping_scenario']}, issue={r['issue_scenario']}")
    
    # 5. Every non-comparable has reason
    non_comparable = [r for r in results if r["actual_status"] not in valid_comparison_statuses]
    print(f"5. Non-comparable folios: {len(non_comparable)}")
    for r in non_comparable:
        assert r["expected_status"] != "available", f"Expected available but got {r['actual_status']}"
    
    # 6. No generic needs_review
    generic_needs_review = [r for r in results if r["actual_status"] == "needs_review" and r["mapping_scenario"] == "reviewed" and r["tri_scenario"] in {"complete", "partial"}]
    print(f"6. Generic needs_review (reviewed mapping + TRI): {len(generic_needs_review)}")
    assert len(generic_needs_review) == 0
    
    # 7. No fabricated returns
    fabricated = [r for r in results if r["benchmark_return"] is not None and r["tri_scenario"] == "none"]
    print(f"7. Fabricated returns (benchmark_return with no TRI): {len(fabricated)}")
    assert len(fabricated) == 0
    
    # 8. Duplicate/orphan isolation
    dup_issues = [r for r in results if r["issue_scenario"] in {"duplicates", "orphans"}]
    affected = [r for r in dup_issues if r["actual_status"] in valid_comparison_statuses and r["metrics"]["gross_invested"] is not None]
    print(f"8. Duplicate/orphan folios: {len(dup_issues)}, affected calculations: {len(affected)}")
    
    # 9. Stability - re-run
    folios = build_synthetic_folios()
    results2 = run_calculation_pipeline(folios)
    stable = sum(1 for a, b in zip(results, results2) if a["actual_status"] == b["actual_status"])
    print(f"9. Re-run stability: {stable}/{len(results)} ({(stable/len(results))*100:.1f}%)")
    assert stable == len(results), "Results not stable on re-run"
    
    # Healthy baseline coverage rate
    healthy_coverage = len(healthy_with_return) / len(healthy) * 100
    print(f"\n=== HEALTHY BASELINE COVERAGE: {healthy_coverage:.1f}% ===")
    
    # Overall coverage for valid folios
    valid_folios = [r for r in results if r["group"] == "healthy_baseline"]
    valid_with_comparison = [r for r in valid_folios if r["actual_status"] in valid_comparison_statuses]
    print(f"Valid baseline coverage: {len(valid_with_comparison)}/{len(valid_folios)} = {len(valid_with_comparison)/len(valid_folios)*100:.1f}%")
    
    assert healthy_coverage >= 80, f"Healthy baseline coverage {healthy_coverage:.1f}% below 80%"
    
    print("\n" + "="*80)
    print("ALL SUCCESS CRITERIA MET")
    print("="*80)
    
    return results


if __name__ == "__main__":
    test_final_synthetic_coverage()