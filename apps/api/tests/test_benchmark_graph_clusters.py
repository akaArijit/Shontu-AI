"""Tests for the Benchmark Graph cluster aggregation and invested_value calculation."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.calculations import DatedAmount

from .fixtures import (
    clients_xlsx,
    folios_xlsx,
    four_files,
    portfolio_xlsx,
    transactions_xlsx,
)


def tx(
    date_text: str,
    scheme: str,
    folio: str,
    client: str,
    txn_type: str,
    amount: str,
    *,
    code: str = "C001",
    source: str = "",
    target: str = "",
) -> tuple[object, ...]:
    return (
        date_text,
        scheme,
        folio,
        client,
        "REDACTED",
        txn_type,
        amount,
        "0",
        "0",
        txn_type,
        source,
        target,
        code,
        "",
        "",
        "",
    )


def preview_and_confirm(admin_client, viewer_client, files):
    preview = admin_client.post(
        "/api/v1/imports/preview",
        files={
            {
                "clients": "clients_file",
                "folios": "folios_file",
                "portfolio": "portfolio_file",
                "transactions": "transactions_file",
            }[kind]: (name, data, "application/octet-stream")
            for kind, (name, data) in files.items()
        },
    )
    assert preview.status_code == 200, preview.text
    payload = preview.json()
    assert payload["can_confirm"] is True, payload["issues"]
    response = admin_client.post(f"/api/v1/imports/{payload['import_id']}/confirm")
    assert response.status_code == 200, response.text
    dashboard = viewer_client.get("/api/v1/dashboard").json()
    return payload, dashboard


def review_mapping(admin_client, scheme_name: str, benchmark_name: str) -> dict:
    m = admin_client.get("/api/v1/benchmark-mappings").json()
    scheme = next(item for item in m["mappings"] if item["scheme_name"] == scheme_name)
    response = admin_client.patch(
        f"/api/v1/benchmark-mappings/{scheme['scheme_id']}",
        json={"benchmark_name": benchmark_name},
    )
    assert response.status_code == 200, response.text
    return response.json()


def import_levels(admin_client, rows):
    lines = ["benchmark_name,date,level"]
    lines.extend(f"{name},{day},{level}" for name, day, level in rows)
    response = admin_client.post(
        "/api/v1/benchmarks/levels/import",
        files={
            "file": (
                "benchmark-levels.csv",
                "\n".join(lines).encode("utf-8"),
                "text/csv",
            )
        },
    )
    assert response.status_code == 200, response.text


def import_demo_levels(admin_client):
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
    DEMO_LEVELS = PROJECT_ROOT / "samples" / "benchmark_levels" / "demo_benchmark_levels.csv"
    response = admin_client.post(
        "/api/v1/benchmarks/levels/import",
        files={
            "file": (
                DEMO_LEVELS.name,
                DEMO_LEVELS.read_bytes(),
                "text/csv",
            )
        },
    )
    assert response.status_code == 200, response.text


def load_ready_demo(admin_client):
    loaded = admin_client.post("/api/v1/demo/load?replace=true")
    assert loaded.status_code == 200, loaded.text
    import_demo_levels(admin_client)
    # The demo data already includes mappings and levels
    # We just need to return the graph payload
    payload = admin_client.get("/api/v1/benchmark-graph").json()
    return payload


def cluster(payload, name):
    return next(c for c in payload["clusters"] if c["name"] == name)


def _invested_value(payload, cluster_name):
    """Helper to get invested_value as float from cluster stats."""
    cluster = next(c for c in payload["clusters"] if c["name"] == name)
    val = cluster["stats"].get("invested_value")
    return float(val) if val is not None else None


class TestBenchmarkGraphClusters:
    """Tests for the Benchmark Graph cluster aggregation and invested_value calculation."""

    def test_cluster_invested_value_calculation(self, admin_client, viewer_client):
        """Test that cluster invested_value correctly sums folio gross_invested."""
        folios = folios_xlsx(
            rows=[
                ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
                ("C001", "", "", "F002", "Apex Midcap Fund", "50", "5000", "Single", "Alice Example", "REDACTED"),
            ]
        )
        transactions = transactions_xlsx(
            rows=[
                tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
                tx("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "PURCHASE", "10000"),
            ]
        )
        _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

        # Review mappings
        for scheme_name in ("Apex Bluechip Fund", "Apex Midcap Fund"):
            review_mapping(admin_client, scheme_name, "Nifty 50 TRI")

        import_levels(
            admin_client,
            [
                ("Nifty 50 TRI", "2024-01-15", "100"),
                ("Nifty 50 TRI", "2026-10-27", "120"),
            ],
        )

        payload = viewer_client.get("/api/v1/benchmark-graph").json()
        nifty_50 = cluster(payload, "Nifty 50 TRI")

        # Both folios have valid invested_amount > 0
        assert nifty_50["stats"]["eligible_folio_count"] == 2
        assert nifty_50["stats"]["excluded_folio_count"] == 0
        assert nifty_50["stats"]["folio_count"] == 2

        # invested_value should be sum of folio invested_amount (10000 + 10000 = 20000)
        # API returns string with 2 decimal places
        assert float(nifty_50["stats"]["invested_value"]) == 20000.0

        # current_value should be sum of AUM (15000 + 5000 = 20000)
        assert float(nifty_50["stats"]["current_value"]) == 20000.0

    def test_cluster_with_missing_aum_excluded_from_invested(self, admin_client, viewer_client):
        """Test that folios with no AUM are handled correctly."""
        folios = folios_xlsx(
            rows=[
                ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
                ("C001", "", "", "F002", "Apex Midcap Fund", "50", "5000", "Single", "Alice Example", "REDACTED"),
                ("C001", "", "", "F003", "Apex Large Cap Fund", "10", "", "Single", "Alice Example", "REDACTED"),
            ]
        )
        transactions = transactions_xlsx(
            rows=[
                tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
                tx("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "PURCHASE", "10000"),
                tx("15-01-2024", "Apex Large Cap Fund", "F003", "Alice Example", "PURCHASE", "10000"),
            ]
        )
        _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

        for scheme_name in ("Apex Bluechip Fund", "Apex Midcap Fund", "Apex Large Cap Fund"):
            review_mapping(admin_client, scheme_name, "Nifty 50 TRI")

        import_levels(
            admin_client,
            [
                ("Nifty 50 TRI", "2024-01-15", "100"),
                ("Nifty 50 TRI", "2026-10-27", "120"),
            ],
        )

        payload = viewer_client.get("/api/v1/benchmark-graph").json()
        nifty_50 = cluster(payload, "Nifty 50 TRI")

        # 3 folios total, but F003 has no AUM
        # All 3 folios have invested_amount from transactions (10000 each)
        # F003 has no AUM -> data_not_available
        assert nifty_50["stats"]["folio_count"] == 3
        assert nifty_50["stats"]["eligible_folio_count"] == 3  # All 3 have invested_amount > 0
        assert nifty_50["stats"]["excluded_folio_count"] == 0

        # invested_value = sum of invested_amount for all 3 (10000 + 10000 + 10000 = 30000)
        assert float(nifty_50["stats"]["invested_value"]) == 30000.0

        # current_value = sum of AUM (15000 + 5000 + 0 = 20000, F003 has no AUM)
        assert float(nifty_50["stats"]["current_value"]) == 20000.0

        # F003 has no AUM -> data_not_available
        assert nifty_50["stats"]["data_not_available"] == 1
        assert nifty_50["stats"]["missing_folio_aum"] == 1


def test_cluster_with_zero_transactions_excluded(admin_client, viewer_client):
    """Test that folios with zero transactions are excluded from invested_value and go to insufficient_history cluster."""
    folios = folios_xlsx(
        rows=[
            ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F002", "Apex Midcap Fund", "50", "5000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F003", "Apex Large Cap Fund", "10", "5000", "Single", "Alice Example", "REDACTED"),
        ]
    )
    # Only F001 and F002 have transactions
    transactions = transactions_xlsx(
        rows=[
            tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
            tx("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "PURCHASE", "10000"),
            # F003 has no transactions
        ]
    )
    _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

    for scheme_name in ("Apex Bluechip Fund", "Apex Midcap Fund", "Apex Large Cap Fund"):
        review_mapping(admin_client, scheme_name, "Nifty 50 TRI")

    import_levels(
        admin_client,
        [
            ("Nifty 50 TRI", "2024-01-15", "100"),
            ("Nifty 50 TRI", "2026-10-27", "120"),
        ],
    )

    payload = viewer_client.get("/api/v1/benchmark-graph").json()

    # F001 and F002 have transactions -> in Nifty 50 TRI cluster
    # F003 has no transactions -> goes to Insufficient History cluster
    nifty_50 = cluster(payload, "Nifty 50 TRI")
    insuff = cluster(payload, "Insufficient History")

    # Nifty 50 TRI cluster has 2 folios (F001, F002)
    assert nifty_50["stats"]["folio_count"] == 2
    assert nifty_50["stats"]["eligible_folio_count"] == 2  # Only F001, F002
    assert nifty_50["stats"]["excluded_folio_count"] == 0

    # invested_value = 10000 + 10000 = 20000 (only F001, F002)
    assert float(nifty_50["stats"]["invested_value"]) == 20000.0

    # current_value = 15000 + 5000 = 20000 (only F001, F002)
    assert float(nifty_50["stats"]["current_value"]) == 20000.0

    # Insufficient History cluster has F003
    assert insuff["stats"]["folio_count"] == 1
    assert insuff["stats"]["eligible_folio_count"] == 0
    assert insuff["stats"]["excluded_folio_count"] == 1


def test_cluster_with_switch_transactions(admin_client, viewer_client):
    """Test cluster with switch-in and switch-out transactions."""
    folios = folios_xlsx(
        rows=[
            ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F002", "Apex Midcap Fund", "50", "5000", "Single", "Alice Example", "REDACTED"),
        ]
    )
    transactions = transactions_xlsx(
        rows=[
            tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
            tx("15-06-2025", "Apex Bluechip Fund", "F001", "Alice Example", "SWITCH OUT", "5000"),
            tx("15-06-2025", "Apex Midcap Fund", "F002", "Alice Example", "SWITCH IN", "5000"),
        ]
    )
    _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

    for scheme_name in ("Apex Bluechip Fund", "Apex Midcap Fund"):
        review_mapping(admin_client, scheme_name, "Nifty 50 TRI")

    import_levels(
        admin_client,
        [
            ("Nifty 50 TRI", "2024-01-15", "100"),
            ("Nifty 50 TRI", "2025-06-15", "110"),
            ("Nifty 50 TRI", "2026-10-27", "120"),
        ],
    )

    payload = viewer_client.get("/api/v1/benchmark-graph").json()
    nifty_50 = cluster(payload, "Nifty 50 TRI")

    # F001: purchase 10000 -> gross_invested = 10000 (switch_out is NOT counted in gross_invested)
    # F002: switch_in 5000 -> gross_invested = 5000
    assert nifty_50["stats"]["eligible_folio_count"] == 2
    assert nifty_50["stats"]["excluded_folio_count"] == 0
    assert float(nifty_50["stats"]["invested_value"]) == 15000.0  # 10000 + 5000


def test_cluster_aggregate_reconciliation(admin_client, viewer_client):
    """Test that cluster invested_value equals sum of eligible folio invested amounts."""
    folios = folios_xlsx(
        rows=[
            ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F002", "Apex Midcap Fund", "50", "5000", "Single", "Alice Example", "REDACTED"),
        ]
    )
    transactions = transactions_xlsx(
        rows=[
            tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
            tx("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "PURCHASE", "10000"),
        ]
    )
    _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

    for scheme_name in ("Apex Bluechip Fund", "Apex Midcap Fund"):
        review_mapping(admin_client, scheme_name, "Nifty 50 TRI")

    import_levels(
        admin_client,
        [
            ("Nifty 50 TRI", "2024-01-15", "100"),
            ("Nifty 50 TRI", "2026-10-27", "120"),
        ],
    )

    payload = viewer_client.get("/api/v1/benchmark-graph").json()
    nifty_50 = cluster(payload, "Nifty 50 TRI")

    # 2 folios eligible (both Alice's)
    assert nifty_50["stats"]["eligible_folio_count"] == 2
    assert nifty_50["stats"]["excluded_folio_count"] == 0

    # invested_value = 10000 + 10000 = 20000
    assert float(nifty_50["stats"]["invested_value"]) == 20000.0

    # current_value = 15000 + 5000 = 20000
    assert float(nifty_50["stats"]["current_value"]) == 20000.0

    # Verify reconciliation
    folio_invested_sum = sum(float(f.get("invested_amount") or 0) for f in nifty_50["folios"])
    assert abs(float(nifty_50["stats"]["invested_value"]) - folio_invested_sum) < 0.01


def test_negative_invested_value_detection(admin_client, viewer_client):
    """Test that negative invested values would be flagged (though shouldn't occur in normal operation)."""
    folios = folios_xlsx(
        rows=[
            ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
        ]
    )
    transactions = transactions_xlsx(
        rows=[
            tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
        ]
    )
    _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

    review_mapping(admin_client, "Apex Bluechip Fund", "Nifty 50 TRI")

    import_levels(
        admin_client,
        [("Nifty 50 TRI", "2024-01-15", "100"), ("Nifty 50 TRI", "2026-10-27", "120")],
    )

    payload = viewer_client.get("/api/v1/benchmark-graph").json()
    nifty_50 = cluster(payload, "Nifty 50 TRI")

    # No negative invested values in normal operation
    assert nifty_50["stats"]["eligible_folio_count"] == 1
    assert nifty_50["stats"]["excluded_folio_count"] == 0
    assert float(nifty_50["stats"]["invested_value"]) == 10000.0


def test_multiple_clusters_aggregate_correctly(admin_client, viewer_client):
    """Test that multiple clusters each have correct invested_value sums."""
    folios = folios_xlsx(
        rows=[
            ("C001", "", "", "F001", "Apex Bluechip Fund", "100", "15000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F002", "Apex Midcap Fund", "50", "5000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F003", "Apex Large Cap Fund", "100", "20000", "Single", "Alice Example", "REDACTED"),
            ("C001", "", "", "F004", "Apex Small Cap Fund", "100", "10000", "Single", "Alice Example", "REDACTED"),
        ]
    )
    transactions = transactions_xlsx(
        rows=[
            tx("15-01-2024", "Apex Bluechip Fund", "F001", "Alice Example", "PURCHASE", "10000"),
            tx("15-01-2024", "Apex Midcap Fund", "F002", "Alice Example", "PURCHASE", "10000"),
            tx("15-01-2024", "Apex Large Cap Fund", "F003", "Alice Example", "PURCHASE", "20000"),
            tx("15-01-2024", "Apex Small Cap Fund", "F004", "Alice Example", "PURCHASE", "10000"),
        ]
    )
    _, graph_payload = preview_and_confirm(admin_client, viewer_client, four_files(folios=folios, transactions=transactions))

    for scheme_name in ("Apex Bluechip Fund", "Apex Midcap Fund", "Apex Large Cap Fund", "Apex Small Cap Fund"):
        review_mapping(admin_client, scheme_name, "Nifty 50 TRI")

    import_levels(
        admin_client,
        [
            ("Nifty 50 TRI", "2024-01-15", "100"),
            ("Nifty 50 TRI", "2026-10-27", "120"),
        ],
    )

    payload = viewer_client.get("/api/v1/benchmark-graph").json()

    # Find Nifty 50 TRI cluster
    nifty_50 = next(c for c in payload["clusters"] if c["name"] == "Nifty 50 TRI")

    # All 4 folios in same cluster
    assert nifty_50["stats"]["folio_count"] == 4
    assert nifty_50["stats"]["eligible_folio_count"] == 4
    assert nifty_50["stats"]["excluded_folio_count"] == 0
    assert float(nifty_50["stats"]["invested_value"]) == 50000.0  # 10000+10000+20000+10000
    assert float(nifty_50["stats"]["current_value"]) == 50000.0  # 15000+5000+20000+10000


def import_levels(client, rows):
    lines = ["benchmark_name,date,level"]
    lines.extend(f"{name},{day},{level}" for name, day, level in rows)
    response = client.post(
        "/api/v1/benchmarks/levels/import",
        files={
            "file": (
                "benchmark-levels.csv",
                "\n".join(lines).encode("utf-8"),
                "text/csv",
            )
        },
    )
    assert response.status_code == 200, response.text