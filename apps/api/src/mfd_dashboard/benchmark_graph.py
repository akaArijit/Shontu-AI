"""Read-only benchmark cluster graph for the dashboard.

Simplified version: uses client-level benchmark comparison from Portfolio Valuation
instead of reconstructing from folio transactions.
"""

from __future__ import annotations

from statistics import fmean
from datetime import date, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from mfd_dashboard.benchmark_data import (
    benchmark_level_summaries,
    load_benchmark_levels,
)
from mfd_dashboard.benchmark_mappings import (
    DEFAULT_BENCHMARK,
    available_benchmark_names,
)
from mfd_dashboard.client_benchmark import get_client_benchmark_comparison
from mfd_dashboard.db.models import UploadBatch
from mfd_dashboard.ingest.values import normalize_header

NEEDS_REVIEW_STATUSES = {
    "mapping_missing",
    "mapping_needs_review",
    "levels_missing",
}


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


def _client_node(client: dict[str, Any]) -> dict[str, Any]:
    """Convert client comparison to graph node format."""
    return {
        "id": f"client:{client['client_id']}",
        "client_id": client["client_id"],
        "client_name": client["client_name"],
        "folio_number": "",
        "scheme_name": "",
        "benchmark_name": client["benchmark_name"] or "Other / Unmapped",
        "benchmark_status": "reviewed" if client["benchmark_name"] else "needs_mapping",
        "aum": client["current_value"],
        "invested_amount": client["purchase_value"],
        "gross_invested": client["purchase_value"],
        "holding_period": client["avg_holding_days"],
        "first_investment_date": None,
        "value_date": None,
        "absolute_return": client["absolute_return"],
        "xirr": client["cagr"],
        "benchmark_return": client["benchmark_return"],
        "benchmark_return_type": "cagr",
        "benchmark_xirr": client["benchmark_return"],
        "folio_comparison_return": client["cagr"] if client["cagr"] is not None else client["absolute_return"],
        "benchmark_difference": client["difference"],
        "benchmark_comparison_status": (
            "available" if client["performance"] in ("ahead", "behind", "in_line")
            else "mapping_needs_review" if client["performance"] == "needs_review" and client.get("comparison_note", "").startswith("Benchmark mapping status")
            else "levels_missing" if client["performance"] == "needs_review"
            else "not_available"
        ),
        "benchmark_comparison_method": "portfolio_valuation",
        "benchmark_comparison_note": client["comparison_note"],
        "benchmark_missing_dates": [],
        "benchmark_missing_date_count": 0,
        "performance": client["performance"],
    }


def _cluster_review_state(
    *,
    benchmark_name: str,
    clients: list[dict[str, Any]],
    available: int,
    not_available: int,
) -> str:
    if not clients:
        return "no_folios"
    if benchmark_name == DEFAULT_BENCHMARK:
        return "needs_mapping"
    statuses = {item["performance"] for item in clients}
    if "needs_review" in statuses:
        return "needs_review"
    if available and not_available:
        return "partial"
    if available:
        return "ready"
    return "no_comparison"


def get_benchmark_graph(db: Session) -> dict[str, Any]:
    """Return benchmark nuclei and their connected client nodes."""

    # Get client-level benchmark comparison
    client_comparison = get_client_benchmark_comparison(db)
    client_rows = client_comparison["clients"]
    summary_data = client_comparison["summary"]

    # Determine if we have any data
    has_data = len(client_rows) > 0

    level_counts = {
        normalize_header(item["benchmark_name"]): item["level_count"]
        for item in benchmark_level_summaries(db)
    }

    # Load all benchmark levels for CAGR calculation
    all_levels = load_benchmark_levels(db)

    # Get valuation date
    batch = db.scalars(
        select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)
    ).first()
    valuation_date = batch.report_date if batch else date.today()
    val_date = valuation_date

    # Build benchmark names from client comparisons
    names = available_benchmark_names(db, include_master=False)
    if any(row["benchmark_name"] is None for row in client_rows):
        names.append(DEFAULT_BENCHMARK)

    clusters_by_key: dict[str, dict[str, Any]] = {}
    for name in names:
        key = normalize_header(name)
        if not key or key in clusters_by_key:
            continue
        clusters_by_key[key] = {
            "id": f"benchmark:{key}",
            "name": name,
            "normalized_name": key,
            "level_count": level_counts.get(key, 0),
            "clients": [],
        }

    for row in client_rows:
        benchmark_name = row["benchmark_name"] or DEFAULT_BENCHMARK
        key = normalize_header(benchmark_name)
        cluster = clusters_by_key.get(key)
        if cluster is None:
            cluster = {
                "id": f"benchmark:{key}",
                "name": benchmark_name,
                "normalized_name": key,
                "level_count": level_counts.get(key, 0),
                "clients": [],
            }
            clusters_by_key[key] = cluster
        cluster["clients"].append(_client_node(row))

    clusters: list[dict[str, Any]] = []
    for cluster in clusters_by_key.values():
        clients = cluster["clients"]
        ahead = sum(1 for item in clients if item["performance"] == "ahead")
        behind = sum(1 for item in clients if item["performance"] == "behind")
        in_line = sum(1 for item in clients if item["performance"] == "in_line")
        needs_review = sum(1 for item in clients if item["performance"] == "needs_review")
        not_available = sum(1 for item in clients if item["performance"] == "not_available")
        available = ahead + behind + in_line
        comparison_clients = [item for item in clients if item["performance"] in ("ahead", "behind", "in_line")]

        # Calculate average holding days for this cluster
        holding_days = [
            item["holding_period"]
            for item in clients
            if item.get("holding_period") is not None
        ]
        avg_holding_days = int(fmean(holding_days)) if holding_days else None

        # Calculate cluster-level benchmark CAGR
        tri_return = None
        tri_return_note = None
        if avg_holding_days is not None:
            cluster_key = normalize_header(cluster["name"])
            levels = all_levels.get(cluster_key, {})
            if levels:
                from_date = val_date - timedelta(days=avg_holding_days)
                tri_return, note = _calculate_benchmark_cagr(levels, from_date, val_date)
                if tri_return is None:
                    tri_return_note = note or f"Benchmark CAGR unavailable for the last {avg_holding_days} days"
            else:
                tri_return_note = "No benchmark levels available"

        # Calculate average client return for comparison
        avg_client_return = _average(
            [item["folio_comparison_return"] for item in comparison_clients]
        )
        avg_benchmark_return = _average(
            [item["benchmark_return"] for item in comparison_clients]
        )

        cluster["stats"] = {
            "folio_count": len(clients),
            "ahead": ahead,
            "behind": behind,
            "in_line": in_line,
            "available": available,
            "not_available": not_available,
            "needs_review": needs_review,
            "missing_folio_aum": sum(1 for item in clients if item["aum"] is None),
            "average_difference": _average(
                [item["benchmark_difference"] for item in comparison_clients]
            ),
            "average_folio_return": avg_client_return,
            "average_benchmark_return": avg_benchmark_return,
            "avg_holding_days": avg_holding_days,
            "benchmark_tri_return": tri_return,
            "benchmark_tri_return_note": tri_return_note,
            "benchmark_return_difference": (
                round(float(avg_client_return) - float(tri_return), 2)
                if tri_return is not None and avg_client_return is not None
                else None
            ),
        }
        cluster["review_state"] = _cluster_review_state(
            benchmark_name=cluster["name"],
            clients=clients,
            available=available,
            not_available=not_available,
        )
        cluster["folios"] = clients
        clusters.append(cluster)

    clusters.sort(
        key=lambda item: (
            item["stats"]["folio_count"] == 0,
            -item["stats"]["folio_count"],
            item["name"].casefold(),
        )
    )

    all_clients = [item for cluster in clusters for item in cluster["folios"]]
    summary = {
        "benchmarks": len(clusters),
        "folios": len(all_clients),
        "ahead": sum(1 for item in all_clients if item["performance"] == "ahead"),
        "behind": sum(1 for item in all_clients if item["performance"] == "behind"),
        "in_line": sum(1 for item in all_clients if item["performance"] == "in_line"),
        "needs_review": sum(1 for item in all_clients if item["performance"] == "needs_review"),
        "not_available": sum(1 for item in all_clients if item["performance"] == "not_available"),
        "missing_folio_aum": sum(1 for item in all_clients if item["aum"] is None),
        "avg_client_return": summary_data.get("avg_client_return"),
        "avg_benchmark_return": summary_data.get("avg_benchmark_return"),
        "avg_difference": summary_data.get("avg_difference"),
        "total_clients": summary_data.get("total_clients"),
        "clients_with_valuation": summary_data.get("clients_with_valuation"),
    }

    return {
        "summary": summary,
        "clusters": clusters,
        "meta": {
            "has_data": has_data,
            "valuation_date": val_date.isoformat() if val_date else None,
            "benchmark_data": "Client-level comparison using Portfolio Valuation",
            "source": "Client-level Portfolio Valuation returns (XIRR/CAGR/absolute)",
        },
    }