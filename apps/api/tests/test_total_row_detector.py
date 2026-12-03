"""Tests for the Portfolio Valuation total row detector."""

from __future__ import annotations

from typing import Any

import pytest

from mfd_dashboard.ingest.total_row_detector import (
    PortfolioTotalRowDetector,
    TotalRowDetectionResult,
)
from mfd_dashboard.ingest.values import clean_text, parse_decimal, clean_code


class DummyTable:
    """Mock table for testing.
    
    Uses canonical column names (like the real Table class) for the mapping.
    """
    def __init__(self, headers: list[str], rows: list[list[Any]]):
        self.headers = headers
        self._rows = rows
        # Map canonical names to column indices (matching real Table class behavior)
        canonical_names = {
            "client_name": "CLIENT NAME",
            "app_code": "APP CODE",
            "iwell_code": "IWELL CODE",
            "iwell_code_2": "IWELL CODE 2",
            "pan": "PAN",
            "balance_units": "BALANCE UNITS",
            "purchase_value": "PURCHASE VALUE",
            "current_value": "CURRENT VALUE",
            "one_day_change": "ONE DAY CHANGE",
            "dividend": "DIVIDEND",
            "avg_holding_days": "AVG HOLDING DAYS",
            "gain": "GAIN",
            "absolute_return": "ABSOLUTE RETURN",
            "cagr": "CAGR",
            "folio_number": "FOLIO NO",
            "scheme_name": "SCHEME NAME",
            "folio_type": "FOLIO TYPE",
            "units": "UNITS",
            "aum": "AUM",
            "txn_type": "TXN TYPE",
            "description": "DESCRIPTION",
            "source_scheme_name": "SOURCE SCHEME NAME",
            "target_scheme_name": "TARGET SCHEME NAME",
            "sip_reg_date": "SIP REG DATE",
            "transaction_date": "TRANSACTION DATE",
            "amount": "AMOUNT",
            "units": "UNITS",
            "nav": "NAV",
        }
        self._mapping = {}
        for canonical, header in canonical_names.items():
            if header in headers:
                idx = headers.index(header)
                self._mapping[canonical] = idx
    
    def value(self, row: tuple[Any, ...], canonical: str) -> Any:
        idx = self._mapping.get(canonical)
        if idx is not None and idx < len(row):
            return row[idx]
        return None


# Column order matching PORTFOLIO_HEADERLESS_HEADERS from xlsx.py
# CLIENT NAME, APP CODE, IWELL CODE, PAN, BALANCE UNITS, PURCHASE VALUE, CURRENT VALUE, ONE DAY CHANGE, DIVIDEND, AVG HOLDING DAYS, GAIN, ABSOLUTE RETURN, CAGR
def _make_portfolio_row(
    client_name: str = "Alice Example",
    app_code: str = "APP001",
    iwell_code: str = "IWELL001",
    pan: str = "",
    balance_units: str = "1000",
    purchase_value: str = "80000",
    current_value: str = "100000",
    one_day_change: str = "100",
    dividend: str = "500",
    avg_holding_days: str = "365",
    gain: str = "20000",
    absolute_return: str = "25.0",
    cagr: str = "12.0",
) -> tuple:
    """Create a standard portfolio row tuple matching the 13-column layout."""
    return (
        client_name,      # client_name
        app_code,         # app_code
        iwell_code,       # iwell_code
        pan,              # pan
        balance_units,    # balance_units
        purchase_value,   # purchase_value
        current_value,    # current_value
        one_day_change,   # one_day_change
        dividend,         # dividend
        avg_holding_days, # avg_holding_days
        gain,             # gain
        absolute_return,  # absolute_return
        cagr,             # cagr
    )


class TestPortfolioTotalRowDetector:
    """Tests for the PortfolioTotalRowDetector."""

    def test_standard_client_row_not_total(self):
        """A standard client row should not be detected as total."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row())]
        )
        row = _make_portfolio_row()
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is False

    def test_grand_total_row_detected(self):
        """Grand Total row should be detected."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Grand Total"))]
        )
        row = _make_portfolio_row("Grand Total")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True
        assert "grand total" in result.reason.casefold()

    def test_total_row_detected(self):
        """Total row should be detected."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Total"))]
        )
        row = _make_portfolio_row("Total")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True

    def test_sub_total_row_detected(self):
        """Sub Total row should be detected."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Sub Total"))]
        )
        row = _make_portfolio_row("Sub Total")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True

    def test_summary_row_detected(self):
        """Summary row should be detected."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Summary"))]
        )
        row = _make_portfolio_row("Summary")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True

    def test_aggregate_row_detected(self):
        """Aggregate row should be detected."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Aggregate"))]
        )
        row = _make_portfolio_row("Aggregate")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True

    def test_portfolio_total_detected(self):
        """Portfolio Total row should be detected."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Portfolio Total"))]
        )
        row = _make_portfolio_row("Portfolio Total")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True

    def test_client_with_total_in_name_not_false_positive(self):
        """A legitimate client name containing 'total' should not be flagged."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Total Financial Services"))]
        )
        row = _make_portfolio_row("Total Financial Services")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is False

    def test_client_with_financial_in_name_not_false_positive(self):
        """A client with 'financial' in name should not be flagged."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Total Financial Advisors"))]
        )
        row = _make_portfolio_row("Total Financial Advisors")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is False

    def test_subtotal_investments_not_false_positive(self):
        """Subtotal Investments should not be flagged as total."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Subtotal Investments"))]
        )
        row = _make_portfolio_row("Subtotal Investments")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is False

    def test_total_without_identifiers_flagged(self):
        """A row with 'Total' name and no identifiers should be flagged."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Total", app_code="", iwell_code="", pan=""))]
        )
        row = _make_portfolio_row("Total", app_code="", iwell_code="", pan="")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is True

    def test_legitimate_client_without_code_not_flagged(self):
        """A legitimate-looking client name without code should not be flagged."""
        detector = PortfolioTotalRowDetector()
        table = DummyTable(
            headers=[
                "CLIENT NAME", "APP CODE", "IWELL CODE", "PAN",
                "BALANCE UNITS", "PURCHASE VALUE", "CURRENT VALUE",
                "ONE DAY CHANGE", "DIVIDEND", "AVG HOLDING DAYS",
                "GAIN", "ABSOLUTE RETURN", "CAGR"
            ],
            rows=[list(_make_portfolio_row("Alice Example", app_code="", iwell_code="", pan=""))]
        )
        row = _make_portfolio_row("Alice Example", app_code="", iwell_code="", pan="")
        
        result = detector.is_total_row(row, table, 1)
        assert result.is_total is False