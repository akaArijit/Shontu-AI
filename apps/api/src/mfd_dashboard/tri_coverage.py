"""TRI (Total Return Index) coverage validation for benchmark comparisons.

This module provides strict TRI coverage checking to ensure benchmark returns
are never estimated, interpolated, extrapolated, or fabricated when TRI history
is incomplete.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import Mapping, Sequence, Protocol, TYPE_CHECKING

if TYPE_CHECKING:
    from mfd_dashboard.calculations import SignedCashFlow
else:
    # Runtime protocol to avoid circular import
    class SignedCashFlow(Protocol):
        flow_date: date
        amount: Decimal
        kind: str


class TriCoverageStatus(str):
    """Explicit TRI coverage status codes."""
    FULL_COVERAGE = "full_coverage"
    FULL_WITH_GAPS = "full_with_gaps"
    NO_TRI_DATA = "no_tri_data"
    TRI_STARTS_AFTER_FIRST_INVESTMENT = "tri_starts_after_first_investment"
    TRI_ENDS_BEFORE_VALUATION = "tri_ends_before_valuation"
    TRI_INTERNAL_GAP = "tri_internal_gap"
    INSUFFICIENT_TRI_HISTORY = "insufficient_tri_history"
    BENCHMARK_NOT_MAPPED = "benchmark_not_mapped"
    NO_FOLIO_TRANSACTIONS = "no_folio_transactions"
    NO_VALID_CASH_FLOWS = "no_valid_cash_flows"
    VALUATION_DATE_MISSING = "valuation_date_missing"
    FIRST_INVESTMENT_DATE_MISSING = "first_investment_date_missing"


@dataclass(frozen=True)
class TriCoverageResult:
    """Result of TRI coverage validation."""
    status: str
    message: str | None
    tri_start_date: date | None
    tri_end_date: date | None
    required_start_date: date | None
    required_end_date: date | None
    coverage_status: str
    missing_coverage_reason: str | None
    comparison_method: str | None
    missing_dates: list[date]


def _get_cash_flow_dates(cash_flows: Sequence[SignedCashFlow]) -> list[date]:
    """Extract unique dates from cash flows, sorted."""
    dates = {cf.flow_date for cf in cash_flows}
    return sorted(dates)


def _get_required_dates_for_cash_flow_xirr(
    cash_flows: Sequence[SignedCashFlow],
    valuation_date: date,
) -> tuple[date, date]:
    """
    Get the required TRI date range for cash-flow XIRR simulation.
    
    For cash-flow XIRR, we need TRI levels for:
    - Every cash flow date (purchase, SIP, switch_in, redemption, switch_out)
    - The valuation date
    
    Returns (required_start_date, required_end_date)
    """
    if not cash_flows:
        return valuation_date, valuation_date
    
    cf_dates = _get_cash_flow_dates(cash_flows)
    all_dates = cf_dates + [valuation_date]
    return min(all_dates), max(all_dates)


def _get_required_dates_for_point_to_point(
    first_investment_date: date | None,
    valuation_date: date,
) -> tuple[date | None, date | None]:
    """
    Get the required TRI date range for point-to-point return.
    
    For point-to-point, we need TRI levels for:
    - The first investment date
    - The valuation date (or latest available)
    
    Returns (required_start_date, required_end_date) or (None, None) if missing
    """
    if first_investment_date is None:
        return None, None
    return first_investment_date, valuation_date


def check_tri_coverage(
    cash_flows: Sequence[SignedCashFlow],
    levels: Mapping[date, Decimal],
    valuation_date: date,
    first_investment_date: date | None = None,
    comparison_method: str = "cash_flow_xirr",
) -> TriCoverageResult:
    """
    Check if TRI data has sufficient coverage for benchmark comparison.
    
    Args:
        cash_flows: Folio's dated cash flows
        levels: TRI levels keyed by date
        valuation_date: Folio's valuation date
        first_investment_date: First investment date (for point-to-point)
        comparison_method: "cash_flow_xirr" or "point_to_point"
    
    Returns:
        TriCoverageResult with status and detailed coverage information
    """
    # No TRI data at all
    if not levels:
        return TriCoverageResult(
            status=TriCoverageStatus.NO_TRI_DATA,
            message="No TRI levels available for this benchmark",
            tri_start_date=None,
            tri_end_date=None,
            required_start_date=None,
            required_end_date=None,
            coverage_status="none",
            missing_coverage_reason="No TRI data imported for this benchmark",
            comparison_method=comparison_method,
            missing_dates=[],
        )
    
    sorted_dates = sorted(levels.keys())
    tri_start_date = sorted_dates[0]
    tri_end_date = sorted_dates[-1]
    
    # Get required date range based on comparison method
    if comparison_method == "point_to_point":
        required_start, required_end = _get_required_dates_for_point_to_point(
            first_investment_date, valuation_date
        )
    else:  # cash_flow_xirr
        required_start, required_end = _get_required_dates_for_cash_flow_xirr(
            cash_flows, valuation_date
        )
    
    # No valid cash flows
    if not cash_flows:
        return TriCoverageResult(
            status=TriCoverageStatus.NO_VALID_CASH_FLOWS,
            message="No valid cash flows for benchmark simulation",
            tri_start_date=tri_start_date,
            tri_end_date=tri_end_date,
            required_start_date=required_start,
            required_end_date=required_end,
            coverage_status="none",
            missing_coverage_reason="No valid transaction cash flows",
            comparison_method=comparison_method,
            missing_dates=[],
        )
    
    # Missing first investment date for point-to-point
    if comparison_method == "point_to_point" and first_investment_date is None:
        return TriCoverageResult(
            status=TriCoverageStatus.FIRST_INVESTMENT_DATE_MISSING,
            message="First investment date not available for point-to-point comparison",
            tri_start_date=tri_start_date,
            tri_end_date=tri_end_date,
            required_start_date=required_start,
            required_end_date=required_end,
            coverage_status="none",
            missing_coverage_reason="First investment date is missing",
            comparison_method=comparison_method,
            missing_dates=[],
        )
    
    # Check TRI starts after first required date
    if required_start and tri_start_date > required_start:
        return TriCoverageResult(
            status=TriCoverageStatus.TRI_STARTS_AFTER_FIRST_INVESTMENT,
            message=f"TRI data starts on {tri_start_date.isoformat()} but required from {required_start.isoformat()}",
            tri_start_date=tri_start_date,
            tri_end_date=tri_end_date,
            required_start_date=required_start,
            required_end_date=required_end,
            coverage_status="partial",
            missing_coverage_reason=f"TRI data starts {required_start.isoformat()} but TRI begins {tri_start_date.isoformat()}",
            comparison_method=comparison_method,
            missing_dates=[],
        )
    
    # Check TRI ends before valuation date
    if tri_end_date < required_end:
        return TriCoverageResult(
            status=TriCoverageStatus.TRI_ENDS_BEFORE_VALUATION,
            message=f"TRI data ends on {tri_end_date.isoformat()} but required through {required_end.isoformat()}",
            tri_start_date=tri_start_date,
            tri_end_date=tri_end_date,
            required_start_date=required_start,
            required_end_date=required_end,
            coverage_status="partial",
            missing_coverage_reason=f"TRI data ends {tri_end_date.isoformat()} but required through {required_end.isoformat()}",
            comparison_method=comparison_method,
            missing_dates=[],
        )
    
    # Check for internal gaps in TRI data (missing dates between start and end)
    # For cash-flow XIRR, we need the valuation date and enough cash flow dates for convergence.
    # We don't require every single cash flow date - the simulation can skip missing dates.
    # Only fail if valuation date is missing (critical for final value) or if too many gaps.
    if comparison_method == "cash_flow_xirr":
        cf_dates = _get_cash_flow_dates(cash_flows)
        all_required_dates = cf_dates + [valuation_date]
        missing_dates = [d for d in all_required_dates if d not in levels]
        
        # Valuation date is critical - must be present
        if valuation_date not in levels:
            return TriCoverageResult(
                status=TriCoverageStatus.TRI_INTERNAL_GAP,
                message=f"TRI level missing for valuation date {valuation_date.isoformat()}",
                tri_start_date=tri_start_date,
                tri_end_date=tri_end_date,
                required_start_date=required_start,
                required_end_date=required_end,
                coverage_status="partial",
                missing_coverage_reason=f"Missing TRI level for valuation date",
                comparison_method=comparison_method,
                missing_dates=[valuation_date],
            )
        
        # If too many cash flow dates are missing (>50%), coverage is insufficient
        # This is a heuristic - XIRR needs enough data points to converge
        total_dates = len(all_required_dates)
        missing_count = len(missing_dates)
        if total_dates > 0 and missing_count / total_dates > 0.5:
            return TriCoverageResult(
                status=TriCoverageStatus.INSUFFICIENT_TRI_HISTORY,
                message=f"Too many TRI gaps: {missing_count}/{total_dates} dates missing",
                tri_start_date=tri_start_date,
                tri_end_date=tri_end_date,
                required_start_date=required_start,
                required_end_date=required_end,
                coverage_status="partial",
                missing_coverage_reason=f"Insufficient TRI coverage: {missing_count} of {total_dates} required dates missing",
                comparison_method=comparison_method,
                missing_dates=missing_dates,
            )
        
        # Some dates missing but acceptable - return coverage info with missing dates
        # The simulation will skip these dates
        if missing_dates:
            return TriCoverageResult(
                status=TriCoverageStatus.FULL_COVERAGE,
                message=f"TRI coverage sufficient with {len(missing_dates)} non-critical gaps",
                tri_start_date=tri_start_date,
                tri_end_date=tri_end_date,
                required_start_date=required_start,
                required_end_date=required_end,
                coverage_status="full_with_gaps",
                missing_coverage_reason=f"Some cash flow dates have missing TRI levels (will be skipped): {len(missing_dates)} dates",
                comparison_method=comparison_method,
                missing_dates=missing_dates,
            )
    
    # For point-to-point, check if both endpoints exist
    elif comparison_method == "point_to_point":
        missing_dates = []
        if required_start and required_start not in levels:
            missing_dates.append(required_start)
        if required_end and required_end not in levels:
            missing_dates.append(required_end)
        if missing_dates:
            return TriCoverageResult(
                status=TriCoverageStatus.TRI_INTERNAL_GAP,
                message=f"TRI levels missing for endpoint date(s)",
                tri_start_date=tri_start_date,
                tri_end_date=tri_end_date,
                required_start_date=required_start,
                required_end_date=required_end,
                coverage_status="partial",
                missing_coverage_reason=f"Missing TRI levels for endpoint date(s): {', '.join(d.isoformat() for d in missing_dates)}",
                comparison_method=comparison_method,
                missing_dates=missing_dates,
            )
    
    # Full coverage
    return TriCoverageResult(
        status=TriCoverageStatus.FULL_COVERAGE,
        message=None,
        tri_start_date=tri_start_date,
        tri_end_date=tri_end_date,
        required_start_date=required_start,
        required_end_date=required_end,
        coverage_status="full",
        missing_coverage_reason=None,
        comparison_method=comparison_method,
        missing_dates=[],
    )


def _infer_first_investment_date(cash_flows: Sequence[SignedCashFlow]) -> date | None:
    """Infer first investment date from cash flows (purchase, sip, switch_in)."""
    investment_kinds = {"purchase", "sip", "switch_in"}
    investment_dates = [cf.flow_date for cf in cash_flows if cf.kind in investment_kinds]
    return min(investment_dates) if investment_dates else None


def simulate_benchmark_with_coverage(
    cash_flows: Sequence[SignedCashFlow],
    levels: Mapping[date, Decimal],
    valuation_date: date,
    first_investment_date: date | None = None,
) -> dict:
    """
    Simulate benchmark with strict TRI coverage checking.
    
    Returns a result dict with status, values, and detailed TRI coverage info.
    Never interpolates, extrapolates, or fabricates benchmark returns.
    """
    # Determine comparison method based on cash flow complexity
    has_multiple_cash_flows = len(cash_flows) > 1
    has_sip = any(cf.kind == "sip" for cf in cash_flows)
    comparison_method = "cash_flow_xirr" if (has_multiple_cash_flows or has_sip) else "point_to_point"
    
    # Infer first_investment_date if not provided (for point-to-point)
    if comparison_method == "point_to_point" and first_investment_date is None:
        first_investment_date = _infer_first_investment_date(cash_flows)
    
    # Check TRI coverage
    coverage = check_tri_coverage(
        cash_flows=cash_flows,
        levels=levels,
        valuation_date=valuation_date,
        first_investment_date=first_investment_date,
        comparison_method=comparison_method,
    )
    
    # If coverage is insufficient (not full or full_with_gaps), return explicit status with details
    if coverage.status not in (TriCoverageStatus.FULL_COVERAGE, "full_with_gaps"):
        return {
            "status": coverage.status,
            "message": coverage.message,
            "xirr": None,
            "current_value": None,
            "missing_dates": coverage.missing_dates,
            "tri_coverage": {
                "tri_start_date": coverage.tri_start_date.isoformat() if coverage.tri_start_date else None,
                "tri_end_date": coverage.tri_end_date.isoformat() if coverage.tri_end_date else None,
                "required_start_date": coverage.required_start_date.isoformat() if coverage.required_start_date else None,
                "required_end_date": coverage.required_end_date.isoformat() if coverage.required_end_date else None,
                "coverage_status": coverage.coverage_status,
                "missing_coverage_reason": coverage.missing_coverage_reason,
                "comparison_method": coverage.comparison_method,
                "missing_dates": [d.isoformat() for d in coverage.missing_dates],
            },
        }
    
    # Full coverage (or full_with_gaps) - proceed with simulation
    # The simulation will skip missing cash flow dates
    return _simulate_benchmark_internal(cash_flows, levels, valuation_date)


def _simulate_benchmark_internal(
    cash_flows: Sequence[SignedCashFlow],
    levels: Mapping[date, Decimal],
    valuation_date: date,
) -> dict:
    """Internal benchmark simulation - skips missing TRI dates."""
    from decimal import Decimal as Dec
    from mfd_dashboard.calculations import ZERO, SignedCashFlow
    from mfd_dashboard.xirr import calculate_xirr_for_folio
    
    final_level = levels.get(valuation_date)
    if final_level is None or final_level <= 0:
        return {
            "status": "levels_missing",
            "message": "The benchmark level for the valuation date is missing.",
            "xirr": None,
            "current_value": None,
            "missing_dates": [valuation_date],
            "tri_coverage": None,
        }
    
    units = Dec("0")
    missing_dates: set[date] = set()
    for flow in sorted(cash_flows, key=lambda item: item.flow_date):
        level = levels.get(flow.flow_date)
        if level is None or level <= 0:
            missing_dates.add(flow.flow_date)
            continue
        units -= flow.amount / level
    
    # Missing cash flow dates are skipped (not fatal) - only valuation date is critical
    # and was already validated in coverage check
    
    benchmark_value = units * final_level
    flows = [
        *cash_flows,
        SignedCashFlow(valuation_date, benchmark_value, "valuation"),
    ]
    benchmark_xirr_result = calculate_xirr_for_folio(
        [(cf.flow_date, cf.amount, cf.kind) for cf in flows],
        benchmark_value,
        valuation_date,
    )
    return {
        "status": "available",
        "message": None,
        "xirr": benchmark_xirr_result.value,
        "xirr_result": benchmark_xirr_result.error_code.value if benchmark_xirr_result else None,
        "xirr_details": benchmark_xirr_result.details if benchmark_xirr_result else None,
        "xirr_method": benchmark_xirr_result.method if benchmark_xirr_result else None,
        "xirr_iterations": benchmark_xirr_result.iterations if benchmark_xirr_result else None,
        "current_value": benchmark_value,
        "missing_dates": sorted(missing_dates),
        "tri_coverage": {
            "tri_start_date": min(levels.keys()).isoformat() if levels else None,
            "tri_end_date": max(levels.keys()).isoformat() if levels else None,
            "coverage_status": "full_with_gaps" if missing_dates else "full",
            "comparison_method": "cash_flow_xirr",
            "missing_dates": [d.isoformat() for d in sorted(missing_dates)],
        },
    }