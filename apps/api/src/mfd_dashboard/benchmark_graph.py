"""Read-only benchmark cluster graph for the dashboard.

Groups folios by their assigned benchmark. Each benchmark becomes one primary
cluster with aggregated metrics and folio-level drill-down.

Special clusters:
- "Unmapped": folios whose scheme has no reviewed benchmark mapping (Other / Unmapped, null, or needs_mapping)
- "No Valuation": folios with reviewed mapping but no client PortfolioValuation
- "Insufficient History": folios with valuation but no usable transaction history or holding period
- "Data Not Available": folios with reviewed mapping, valuation, holding period, but missing TRI data
"""

from __future__ import annotations

from statistics import fmean
from datetime import date, timedelta
from typing import Any, Literal
from collections import defaultdict

from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload

from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.benchmark_mappings import DEFAULT_BENCHMARK, available_benchmark_names
from mfd_dashboard.calculations import (
    DatedAmount,
    calculate_folio_metrics,
    point_to_point_return,
    simulate_benchmark,
)
from mfd_dashboard.benchmark_mappings import DEFAULT_BENCHMARK, available_benchmark_names
from mfd_dashboard.db.models import (
    Client,
    Folio,
    PortfolioValuation,
    Scheme,
    SchemeBenchmark,
    Transaction,
    UploadBatch,
)
from mfd_dashboard.ingest.values import normalize_header

# Primary status types for folios
FolioPrimaryStatus = Literal[
    "unmapped",
    "no_valuation",
    "insufficient_history",
    "data_not_available",
    "ahead",
    "behind",
    "in_line",
]


def _average(values: list[float | None]) -> float | None:
    present = [float(value) for value in values if value is not None]
    return round(fmean(present), 4) if present else None


def _calculate_benchmark_cagr(
    levels: dict[date, float],
    from_date: date,
    to_date: date,
) -> tuple[float | None, str | None]:
    """Calculate annualized CAGR for a benchmark over a date range.

    Returns (cagr, note) where note explains why CAGR couldn't be calculated if None.
    """
    if not levels:
        return None, "No TRI data available"

    sorted_dates = sorted(levels.keys())
    earliest_date = sorted_dates[0]
    latest_date = sorted_dates[-1]

    # Adjust from_date if it's before earliest available data
    effective_from_date = from_date
    if from_date < earliest_date:
        effective_from_date = earliest_date

    # Adjust to_date if it's after latest available data
    effective_to_date = to_date
    if to_date > latest_date:
        effective_to_date = latest_date

    from_level = None
    for d, v in sorted(levels.items()):
        if d <= effective_from_date:
            from_level = float(v)
        else:
            break

    to_level = None
    for d, v in sorted(levels.items()):
        if d <= effective_to_date:
            to_level = float(v)
        else:
            break

    if from_level is None or to_level is None or from_level == 0:
        if from_level is None:
            return None, f"TRI data starts {earliest_date}; cluster holding period begins {from_date}"
        if to_level is None:
            return None, f"TRI data ends {latest_date}; valuation date {to_date} is after available data"
        return None, "Invalid TRI level (zero)"

    days = (effective_to_date - effective_from_date).days
    if days <= 0:
        return None, "Invalid date range for CAGR calculation"
    years = days / 365.25

    try:
        cagr = ((to_level / from_level) ** (1.0 / years) - 1) * 100
        return round(cagr, 2), None
    except (OverflowError, ZeroDivisionError):
        return None, "CAGR calculation overflow or division by zero"


def _calculate_benchmark_return(
    levels: dict[date, float],
    cash_flows: list[tuple[date, Decimal, str]],
    valuation_date: date,
) -> tuple[float | None, str | None, list[date]]:
    """
    Calculate benchmark return for a folio's cash flows.
    
    Returns (benchmark_return, note, missing_dates)
    """
    if not cash_flows:
        return None, "No cash flows available", []

    levels = {k: float(v) for k, v in levels.items()}
    if not levels:
        return None, "No TRI data available", []

    sorted_dates = sorted(levels.keys())
    latest_tri_date = sorted_dates[-1]

    # For XIRR comparison, we need TRI data for all cash flow dates plus valuation date
    required_dates = {cf[0] for cf in cash_flows}
    required_dates.add(valuation_date)

    missing_dates = [d for d in required_dates if d not in levels]
    if missing_dates:
        return None, f"Missing TRI levels for dates: {[d.isoformat() for d in missing_dates]}", missing_dates

    # Simulate benchmark using the folio's cash flows
    # This is a simplified version - in production we'd use the simulate_benchmark function
    # but here we need to work with the raw levels
    
    # For now, use point-to-point for lump sum, XIRR for multiple flows
    # This is handled by the caller using the calculations module
    
    return None, "Not implemented in this helper", []


def _classify_folio(
    folio: Folio,
    valuation: PortfolioValuation | None,
    benchmark_levels: dict[str, dict[date, float]],
    valuation_date: date,
) -> tuple[Literal[
    "unmapped",
    "no_valuation",
    "insufficient_history",
    "data_not_available",
    "tri_starts_after_first_investment",
    "tri_ends_before_valuation",
    "tri_internal_gap",
    "insufficient_tri_history",
    "ahead",
    "behind",
    "in_line",
], float | None, float | None, str | None, str | None, list[date], float | None, float | None, float | None, dict | None]:
    """
    Classify a folio and calculate its benchmark comparison.
    
    Returns:
        (primary_status, benchmark_return, benchmark_difference, comparison_note, 
         comparison_method, benchmark_missing_dates, folio_return, benchmark_xirr, folio_xirr, tri_coverage)
    """
    scheme = folio.scheme
    client = folio.client
    mapping = scheme.benchmark if scheme else None

    benchmark_name = mapping.benchmark_name if mapping else None
    normalized_benchmark = normalize_header(benchmark_name) if benchmark_name else None
    mapping_status = mapping.status if mapping else "needs_mapping"

    # Get folio-specific metrics using folio's own transactions
    folio_transactions = folio.transactions
    dated_transactions = [
        DatedAmount(
            flow_date=item.transaction_date,
            amount=item.amount,
            kind=item.transaction_type,
        )
        for item in folio_transactions
    ]
    valuation_date_folio = folio.value_date or date.today()
    metrics = calculate_folio_metrics(
        dated_transactions,
        current_value=folio.aum,
        valuation_date=folio.value_date or date.today(),
    )

    # Check for buy transactions (purchase, sip, switch_in)
    has_buy_transactions = any(
        t.transaction_type in ("buy", "switch_in", "purchase", "sip")
        for t in folio_transactions
    )

    # 1. UNMAPPED
    if not mapping or not benchmark_name or benchmark_name == DEFAULT_BENCHMARK or mapping_status == "needs_mapping":
        return "unmapped", None, None, "No benchmark mapping", None, [], None, None, None, None

    # 2. NO VALUATION - only if no client PortfolioValuation row exists
    # (folio.aum being None is tracked separately as missing_folio_aum, not as no_valuation)
    if not folio.client_id:
        return "no_valuation", None, None, "No client PortfolioValuation", None, [], None, None, None, None

    # 3. INSUFFICIENT HISTORY
    if not folio_transactions:
        return "insufficient_history", None, None, "No transaction history", None, [], None, None, None, None
    if not any(t.transaction_type in ("buy", "switch_in", "purchase", "sip") for t in folio_transactions):
        return "insufficient_history", None, None, "No purchase/SIP/switch-in transaction", None, [], None, None, None, None

    # 4. DATA NOT AVAILABLE - check benchmark levels
    levels = benchmark_levels.get(normalized_benchmark, {})
    if not levels:
        return "data_not_available", None, None, "No TRI levels for benchmark", None, [], None, None, None, None

    # 5. Calculate folio return using folio's own metrics
    folio_return = metrics.get("xirr")
    if folio_return is None:
        folio_return = metrics.get("absolute_return")
        if folio_return is not None:
            folio_return = float(folio_return)
    else:
        folio_return = float(folio_return)
    
    folio_holding_period = metrics.get("holding_period")
    if folio_holding_period is None:
        return "insufficient_history", None, None, "Holding period not available", None, [], None, None, None, None

    # Get benchmark levels for this folio's benchmark
    normalized_benchmark = normalize_header(folio.scheme.benchmark.benchmark_name) if folio.scheme and folio.scheme.benchmark else None
    levels = benchmark_levels.get(normalized_benchmark, {})
    if not levels:
        return "data_not_available", None, None, "No TRI levels for benchmark", None, [], None, None, None, None

    # Use folio's cash flows for benchmark simulation
    cash_flows = metrics.get("cash_flows", [])
    if not cash_flows:
        return "insufficient_history", None, None, "No valid cash flows for benchmark simulation", None, [], None, None, None, None

    # Use simulate_benchmark with folio's cash flows (includes strict TRI coverage checking)
    first_investment_date = metrics.get("first_investment_date")
    result = simulate_benchmark(cash_flows, levels, folio.value_date or date.today(), first_investment_date)
    
    benchmark_xirr = result.get("xirr")
    benchmark_note = result.get("message")
    benchmark_missing_dates = result.get("missing_dates", [])
    tri_coverage = result.get("tri_coverage")

    # Check the new detailed status codes
    result_status = result.get("status")
    if result_status != "available":
        # Map the new detailed status codes to primary status
        if result_status in ("no_tri_data", "tri_starts_after_first_investment", 
                             "tri_ends_before_valuation", "tri_internal_gap", 
                             "insufficient_tri_history"):
            return result_status, None, None, benchmark_note or "Benchmark comparison unavailable", None, benchmark_missing_dates, None, None, None, tri_coverage
        else:
            # levels_missing, etc.
            return "data_not_available", None, None, benchmark_note or "Benchmark comparison unavailable", None, benchmark_missing_dates, None, None, None, tri_coverage

    benchmark_return = float(benchmark_xirr) if benchmark_xirr is not None else None
    folio_xirr = float(folio_return) if folio_return is not None else None

    if benchmark_return is None or folio_xirr is None:
        return "data_not_available", None, None, "Return calculation failed", None, [], None, None, None, tri_coverage

    benchmark_difference = round(folio_xirr - benchmark_return, 2)
    comparison_method = "cash_flow_xirr"

    if benchmark_difference > 0.5:
        return "ahead", benchmark_return, benchmark_difference, None, comparison_method, [], float(folio_xirr), benchmark_return, folio_xirr, tri_coverage
    elif benchmark_difference < -0.5:
        return "behind", benchmark_return, benchmark_difference, None, comparison_method, [], float(folio_xirr), benchmark_return, folio_xirr, tri_coverage
    else:
        return "in_line", benchmark_return, benchmark_difference, None, comparison_method, [], float(folio_xirr), benchmark_return, folio_xirr, tri_coverage


def _folio_node(
    folio: Folio,
    valuation: PortfolioValuation | None,
    benchmark_levels: dict[str, dict[date, float]],
    valuation_date: date,
) -> dict[str, Any]:
    """Convert a folio to graph node format with benchmark comparison."""
    scheme = folio.scheme
    client = folio.client
    mapping = scheme.benchmark if scheme else None

    benchmark_name = mapping.benchmark_name if mapping else None
    normalized_benchmark = normalize_header(benchmark_name) if benchmark_name else None
    mapping_status = mapping.status if mapping else "needs_mapping"

    # Use folio's own metrics
    folio_transactions = folio.transactions
    dated_transactions = [
        DatedAmount(
            flow_date=item.transaction_date,
            amount=item.amount,
            kind=item.transaction_type,
        )
        for item in folio_transactions
    ]
    folio_valuation_date = folio.value_date or date.today()
    metrics = calculate_folio_metrics(
        dated_transactions,
        current_value=folio.aum,
        valuation_date=folio.value_date or date.today(),
    )

    # Classify the folio
    primary_status, benchmark_return, benchmark_difference, comparison_note, comparison_method, benchmark_missing_dates, folio_return, benchmark_xirr, folio_xirr, tri_coverage = _classify_folio(
        folio, valuation, benchmark_levels, valuation_date
    )

    # Build node with primary status and detailed info
    return {
        "id": f"folio:{folio.id}",
        "folio_id": folio.id,
        "client_id": client.id if client else None,
        "client_name": client.name if client else "Unassigned",
        "folio_number": folio.folio_number,
        "scheme_name": folio.scheme.name if folio.scheme else "Unknown Scheme",
        "benchmark_name": mapping.benchmark_name if mapping else DEFAULT_BENCHMARK,
        "benchmark_status": mapping_status,
        "aum": float(folio.aum) if folio.aum is not None else None,
        "invested_amount": metrics.get("gross_invested"),
        "gross_invested": metrics.get("gross_invested"),
        "net_invested": metrics.get("net_invested"),
        "holding_period": metrics.get("holding_period"),
        "first_investment_date": metrics.get("first_investment_date"),
        "value_date": folio.value_date.isoformat() if folio.value_date else None,
        "absolute_return": float(metrics.get("absolute_return")) if metrics.get("absolute_return") is not None else None,
        "xirr": metrics.get("xirr"),
        "benchmark_xirr": benchmark_xirr if 'benchmark_xirr' in locals() else None,
        "benchmark_return": benchmark_return,
        "benchmark_return_type": "xirr" if benchmark_return is not None else None,
        "folio_comparison_return": float(folio_xirr) if 'folio_xirr' in locals() and folio_xirr is not None else None,
        "benchmark_difference": benchmark_difference if 'benchmark_difference' in locals() else None,
        "benchmark_comparison_status": primary_status,
        "benchmark_comparison_method": comparison_method if 'comparison_method' in locals() else None,
        "benchmark_comparison_note": comparison_note if 'comparison_note' in locals() else None,
        "benchmark_missing_dates": benchmark_missing_dates if 'benchmark_missing_dates' in locals() else [],
        "benchmark_missing_date_count": len(benchmark_missing_dates) if 'benchmark_missing_dates' in locals() else 0,
        "performance": primary_status,
        "tri_coverage": tri_coverage,
    }


def _cluster_review_state(
    *,
    benchmark_name: str,
    folios: list[dict[str, Any]],
    ahead: int,
    behind: int,
    in_line: int,
    needs_review: int,
    data_not_available: int,
    no_valuation: int,
    insufficient_history: int,
) -> str:
    if not folios:
        return "no_folios"
    if benchmark_name == DEFAULT_BENCHMARK:
        return "needs_mapping"
    if any(f["performance"] == "unmapped" for f in folios):
        return "needs_mapping"
    if any(f["performance"] == "no_valuation" for f in folios):
        return "needs_valuation"
    if any(f["performance"] == "insufficient_history" for f in folios):
        return "insufficient_history"
    # New detailed TRI coverage statuses are treated as data_not_available for cluster state
    tri_coverage_statuses = {
        "data_not_available", 
        "tri_starts_after_first_investment", 
        "tri_ends_before_valuation", 
        "tri_internal_gap", 
        "insufficient_tri_history",
        "no_tri_data"
    }
    if any(f["performance"] in tri_coverage_statuses for f in folios):
        return "data_not_available"
    if ahead + behind + in_line > 0:
        return "ready"
    return "no_comparison"


def get_benchmark_graph(db: Session) -> dict[str, Any]:
    """Return benchmark nuclei and their connected folio nodes.

    Groups folios by their assigned benchmark. Each benchmark becomes one cluster.
    Special clusters for Unmapped, No Valuation, Insufficient History.
    """

    # Load all folios with relationships
    folios = db.scalars(
        select(Folio)
        .options(
            joinedload(Folio.scheme).joinedload(Scheme.benchmark),
            joinedload(Folio.client),
            joinedload(Folio.transactions),
        )
        .order_by(Folio.id)
    ).unique().all()

    # Load benchmark levels for CAGR calculation
    all_levels = load_benchmark_levels(db)

    # Get valuation date
    batch = db.scalars(
        select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)
    ).first()
    valuation_date = batch.report_date if batch else date.today()

    # Group folios by benchmark using the new classification
    clusters_by_benchmark: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unmapped_folios: list[dict[str, Any]] = []
    no_valuation_folios: list[dict[str, Any]] = []
    insufficient_history_folios: list[dict[str, Any]] = []

    for folio in folios:
        scheme = folio.scheme
        mapping = scheme.benchmark if scheme else None

        node = _folio_node(folio, None, all_levels, date.today())

        # Route to appropriate cluster based on primary status
        if node["performance"] == "unmapped":
            unmapped_folios.append(node)
        elif node["performance"] == "no_valuation":
            no_valuation_folios.append(node)
        elif node["performance"] == "insufficient_history":
            insufficient_history_folios.append(node)
        else:
            benchmark_name = mapping.benchmark_name if scheme and scheme.benchmark else None
            if benchmark_name and benchmark_name != DEFAULT_BENCHMARK:
                clusters_by_benchmark[benchmark_name].append(node)

    # Get all available benchmark names (from keyword rules / configuration)
    available_benchmarks = available_benchmark_names(db, include_master=False)
    # Remove DEFAULT_BENCHMARK from available if present
    available_benchmarks = [b for b in available_benchmarks if b != DEFAULT_BENCHMARK]

    # Build clusters
    clusters: list[dict[str, Any]] = []

    # Regular benchmark clusters - include ALL configured benchmarks, even empty ones
    for benchmark_name in available_benchmarks:
        folio_nodes = clusters_by_benchmark.get(benchmark_name, [])
        normalized_benchmark = normalize_header(benchmark_name)
        levels = all_levels.get(normalized_benchmark, {})
        level_count = len(levels)

        # Calculate cluster stats
        ahead = sum(1 for f in folio_nodes if f["performance"] == "ahead")
        behind = sum(1 for f in folio_nodes if f["performance"] == "behind")
        in_line = sum(1 for f in folio_nodes if f["performance"] == "in_line")
        data_not_available = sum(1 for f in folio_nodes if f["performance"] == "data_not_available")
        no_valuation = sum(1 for f in folio_nodes if f["performance"] == "no_valuation")
        insufficient_history = sum(1 for f in folio_nodes if f["performance"] == "insufficient_history")

        # Portfolio weight and values - calculate with proper eligible/excluded tracking
        eligible_folios = []
        excluded_folios = []
        for f in folio_nodes:
            invested_amt = f.get("invested_amount")
            # Eligible: has valid invested_amount > 0
            if invested_amt is not None and invested_amt > 0:
                eligible_folios.append(f)
            else:
                excluded_folios.append(f)

        total_invested = sum(f.get("invested_amount") or 0 for f in eligible_folios)
        total_current = sum(f.get("aum") or 0 for f in folio_nodes)

        # Validate: invested_value must equal sum of eligible folio invested amounts
        # (with rounding tolerance)
        invested_sum_check = sum(f.get("invested_amount") or 0 for f in eligible_folios)
        if abs(total_invested - invested_sum_check) > 0.01:
            # This should never happen - validation check
            pass  # In production, could log a warning

        # Check for negative invested values (should not happen in normal operation)
        negative_invested = [f for f in eligible_folios if (f.get("invested_amount") or 0) < 0]
        if negative_invested:
            pass  # In production, could log a warning about negative invested values

        # Calculate average holding days
        holding_days = [f.get("holding_period") for f in folio_nodes if f.get("holding_period") is not None]
        avg_holding_days = int(fmean(holding_days)) if holding_days else None

        # Calculate cluster-level benchmark CAGR
        tri_return = None
        tri_return_note = None
        if avg_holding_days is not None:
            from_date = date.today() - timedelta(days=avg_holding_days)
            tri_return, note = _calculate_benchmark_cagr(levels, from_date, date.today())
            if tri_return is None:
                tri_return_note = note or f"Benchmark CAGR unavailable for the last {avg_holding_days} days"
        else:
            tri_return_note = "No holding period data"

        # Client count
        client_ids = set(f["client_id"] for f in folio_nodes if f["client_id"] is not None)
        client_count = len(client_ids)

        # Folio return (using folio XIRR)
        avg_folio_return = _average([f.get("xirr") for f in folio_nodes if f.get("xirr") is not None])
        avg_benchmark_return = _average([f.get("benchmark_return") for f in folio_nodes if f.get("benchmark_return") is not None])

        cluster = {
            "id": f"benchmark:{normalize_header(benchmark_name)}",
            "name": benchmark_name,
            "normalized_name": normalize_header(benchmark_name),
            "level_count": level_count,
            "folios": folio_nodes,
            "stats": {
                "folio_count": len(folio_nodes),
                "eligible_folio_count": len(eligible_folios),
                "excluded_folio_count": len(excluded_folios),
                "client_count": client_count,
                "invested_value": round(total_invested, 2) if total_invested else None,
                "current_value": round(total_current, 2) if total_current else None,
                "portfolio_weight": None,  # Will calculate after all clusters
                "ahead": ahead,
                "behind": behind,
                "in_line": in_line,
                "data_not_available": data_not_available,
                "no_valuation": no_valuation,
                "insufficient_history": insufficient_history,
                "missing_folio_aum": sum(1 for f in folio_nodes if f.get("aum") is None),
                "average_difference": _average([f.get("benchmark_difference") for f in folio_nodes if f.get("benchmark_difference") is not None]),
                "average_folio_return": avg_folio_return,
                "average_benchmark_return": avg_benchmark_return,
                "avg_holding_days": avg_holding_days,
                "benchmark_tri_return": tri_return,
                "benchmark_tri_return_note": tri_return_note,
                "benchmark_return_difference": (
                    round(float(avg_folio_return) - float(tri_return), 2)
                    if tri_return is not None and avg_folio_return is not None
                    else None
                ),
            },
            "review_state": _cluster_review_state(
                benchmark_name=benchmark_name,
                folios=folio_nodes,
                ahead=ahead,
                behind=behind,
                in_line=in_line,
                needs_review=0,
                data_not_available=data_not_available,
                no_valuation=no_valuation,
                insufficient_history=insufficient_history,
            ),
        }
        clusters.append(cluster)

    # No Valuation cluster
    if no_valuation_folios:
        total_invested = sum(f.get("invested_amount") or 0 for f in no_valuation_folios)
        total_current = sum(f.get("aum") or 0 for f in no_valuation_folios)
        client_ids = set(f["client_id"] for f in no_valuation_folios if f["client_id"] is not None)

        # Determine eligible vs excluded folios for no_valuation cluster
        nv_eligible = [f for f in no_valuation_folios if f.get("invested_amount") is not None and f.get("invested_amount") > 0]
        nv_excluded = [f for f in no_valuation_folios if not (f.get("invested_amount") is not None and f.get("invested_amount") > 0)]

        cluster = {
            "id": "benchmark:no_valuation",
            "name": "No Valuation",
            "normalized_name": "no_valuation",
            "level_count": 0,
            "folios": no_valuation_folios,
            "stats": {
                "folio_count": len(no_valuation_folios),
                "eligible_folio_count": len(nv_eligible),
                "excluded_folio_count": len(nv_excluded),
                "client_count": len(client_ids),
                "invested_value": round(total_invested, 2) if total_invested else None,
                "current_value": round(total_current, 2) if total_current else None,
                "portfolio_weight": None,
                "ahead": 0,
                "behind": 0,
                "in_line": 0,
                "data_not_available": 0,
                "no_valuation": len(no_valuation_folios),
                "insufficient_history": 0,
                "missing_folio_aum": sum(1 for f in no_valuation_folios if f.get("aum") is None),
                "average_difference": None,
                "average_folio_return": None,
                "average_benchmark_return": None,
                "avg_holding_days": None,
                "benchmark_tri_return": None,
                "benchmark_tri_return_note": "No client PortfolioValuation",
                "benchmark_return_difference": None,
            },
            "review_state": "needs_valuation",
        }
        clusters.append(cluster)

    # Insufficient History cluster
    if insufficient_history_folios:
        total_invested = sum(f.get("invested_amount") or 0 for f in insufficient_history_folios)
        total_current = sum(f.get("aum") or 0 for f in insufficient_history_folios)
        client_ids = set(f["client_id"] for f in insufficient_history_folios if f["client_id"] is not None)

        ih_eligible = [f for f in insufficient_history_folios if f.get("invested_amount") is not None and f.get("invested_amount") > 0]
        ih_excluded = [f for f in insufficient_history_folios if not (f.get("invested_amount") is not None and f.get("invested_amount") > 0)]

        cluster = {
            "id": "benchmark:insufficient_history",
            "name": "Insufficient History",
            "normalized_name": "insufficient_history",
            "level_count": 0,
            "folios": insufficient_history_folios,
            "stats": {
                "folio_count": len(insufficient_history_folios),
                "eligible_folio_count": len(ih_eligible),
                "excluded_folio_count": len(ih_excluded),
                "client_count": len(client_ids),
                "invested_value": round(total_invested, 2) if total_invested else None,
                "current_value": round(total_current, 2) if total_current else None,
                "portfolio_weight": None,
                "ahead": 0,
                "behind": 0,
                "in_line": 0,
                "data_not_available": 0,
                "no_valuation": 0,
                "insufficient_history": len(insufficient_history_folios),
                "missing_folio_aum": sum(1 for f in insufficient_history_folios if f.get("aum") is None),
                "average_difference": None,
                "average_folio_return": None,
                "average_benchmark_return": None,
                "avg_holding_days": None,
                "benchmark_tri_return": None,
                "benchmark_tri_return_note": "No transaction history or holding period",
                "benchmark_return_difference": None,
            },
            "review_state": "insufficient_history",
        }
        clusters.append(cluster)

    # Unmapped cluster
    if unmapped_folios:
        total_invested = sum(f.get("invested_amount") or 0 for f in unmapped_folios)
        total_current = sum(f.get("aum") or 0 for f in unmapped_folios)
        client_ids = set(f["client_id"] for f in unmapped_folios if f["client_id"] is not None)

        um_eligible = [f for f in unmapped_folios if f.get("invested_amount") is not None and f.get("invested_amount") > 0]
        um_excluded = [f for f in unmapped_folios if not (f.get("invested_amount") is not None and f.get("invested_amount") > 0)]

        cluster = {
            "id": f"benchmark:{normalize_header(DEFAULT_BENCHMARK)}",
            "name": DEFAULT_BENCHMARK,
            "normalized_name": normalize_header(DEFAULT_BENCHMARK),
            "level_count": 0,
            "folios": unmapped_folios,
            "stats": {
                "folio_count": len(unmapped_folios),
                "eligible_folio_count": len(um_eligible),
                "excluded_folio_count": len(um_excluded),
                "client_count": len(client_ids),
                "invested_value": round(total_invested, 2) if total_invested else None,
                "current_value": round(total_current, 2) if total_current else None,
                "portfolio_weight": None,
                "ahead": 0,
                "behind": 0,
                "in_line": 0,
                "data_not_available": 0,
                "no_valuation": 0,
                "insufficient_history": 0,
                "missing_folio_aum": sum(1 for f in unmapped_folios if f.get("aum") is None),
                "average_difference": None,
                "average_folio_return": None,
                "average_benchmark_return": None,
                "avg_holding_days": None,
                "benchmark_tri_return": None,
                "benchmark_tri_return_note": "No benchmark mapping",
                "benchmark_return_difference": None,
            },
            "review_state": "needs_mapping",
        }
        clusters.append(cluster)

    # Calculate portfolio weights
    total_portfolio_value = sum(c["stats"]["current_value"] or 0 for c in clusters)
    for cluster in clusters:
        if total_portfolio_value > 0 and cluster["stats"]["current_value"]:
            cluster["stats"]["portfolio_weight"] = round(
                (cluster["stats"]["current_value"] / total_portfolio_value) * 100, 2
            )

    # Sort clusters: special clusters last, then by folio count desc
    def cluster_sort_key(c: dict[str, Any]) -> tuple:
        is_special = c["id"] in (
            "benchmark:no_valuation",
            "benchmark:insufficient_history",
            f"benchmark:{normalize_header(DEFAULT_BENCHMARK)}",
        )
        return (is_special, -c["stats"]["folio_count"], c["name"].casefold())

    clusters.sort(key=cluster_sort_key)

    # Build reconciliation data (7 primary categories)
    all_folios = [f for c in clusters for f in c["folios"]]
    total_folios = len(folios)
    folios_unmapped = len(unmapped_folios)
    folios_no_valuation = len(no_valuation_folios)
    folios_insufficient_history = len(insufficient_history_folios)
    folios_data_not_available = len([f for f in all_folios if f["performance"] == "data_not_available"])
    folios_ahead = sum(1 for f in all_folios if f["performance"] == "ahead")
    folios_behind = sum(1 for f in all_folios if f["performance"] == "behind")
    folios_in_line = sum(1 for f in all_folios if f["performance"] == "in_line")

    # In Benchmark Clusters is a derived subtotal: data_not_available + ahead + behind + in_line
    folios_in_benchmark_clusters = folios_data_not_available + folios_ahead + folios_behind + folios_in_line

    reconciliation = {
        "total_folios": total_folios,
        "folios_in_benchmark_clusters": folios_in_benchmark_clusters,
        "folios_unmapped": folios_unmapped,
        "folios_no_valuation": folios_no_valuation,
        "folios_insufficient_history": folios_insufficient_history,
        "folios_data_not_available": folios_data_not_available,
        "folios_ahead": folios_ahead,
        "folios_behind": folios_behind,
        "folios_in_line": folios_in_line,
        "reconciles": total_folios == (
            folios_unmapped + folios_no_valuation + folios_insufficient_history + 
            folios_data_not_available + folios_ahead + folios_behind + folios_in_line
        ),
    }

    # Summary statistics
    all_clients = all_folios
    summary = {
        "benchmarks": len([c for c in clusters if c["id"] not in ("benchmark:no_valuation", "benchmark:insufficient_history", f"benchmark:{normalize_header(DEFAULT_BENCHMARK)}")]),
        "folios": len(all_clients),
        "ahead": sum(1 for f in all_clients if f["performance"] == "ahead"),
        "behind": sum(1 for f in all_clients if f["performance"] == "behind"),
        "in_line": sum(1 for f in all_clients if f["performance"] == "in_line"),
        "data_not_available": sum(1 for f in all_clients if f["performance"] == "data_not_available"),
        "no_valuation": sum(1 for f in all_clients if f["performance"] == "no_valuation"),
        "insufficient_history": sum(1 for f in all_clients if f["performance"] == "insufficient_history"),
        "unmapped": sum(1 for f in all_clients if f["performance"] == "unmapped"),
        "missing_folio_aum": sum(1 for f in all_clients if f.get("aum") is None),
        "total_invested_value": round(sum(c["stats"]["invested_value"] or 0 for c in clusters), 2),
        "total_current_value": round(total_portfolio_value, 2),
    }

    return {
        "summary": summary,
        "clusters": clusters,
        "reconciliation": reconciliation,
        "meta": {
            "has_data": len(folios) > 0,
            "valuation_date": date.today().isoformat(),
            "benchmark_data": "Folio-level benchmark grouping with TRI comparison",
            "source": "Scheme benchmark mappings + folio AUM + folio transaction XIRR",
        },
    }