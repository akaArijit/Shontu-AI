"""Regression test for UnboundLocalError in _parse_folios.

The bug: _parse_folios used `parsed.issues` before `parsed` was initialized.
This test ensures the bug is caught and the fix works.

The fix: Move `parsed = ParsedFile(...)` initialization before the
sensitive column validation loop.
"""

import pytest
from mfd_dashboard.ingest.service import _parse_folios, ParsedFile


class MockTable:
    """Minimal mock table for testing _parse_folios."""
    
    def __init__(self, **kwargs):
        self.data_rows_list = kwargs.get("data_rows_list", [{"folio_number": "F001", "scheme_name": "Test Fund", "aum": "100000"}])
        self.missing_required = kwargs.get("missing_required", [])
        self._detected = kwargs.get("_detected", {"folios": {"folio_number": "FOLIO NO", "scheme_name": "SCHEME NAME"}})
        self.sensitive_columns = kwargs.get("sensitive_columns", [])
        self.missing_required = kwargs.get("missing_required", [])
        self.duplicate_targets = []
        self.source = "test.xlsx"
        self.title_rows = []
        self.headerless = False
        self.layout_warning = None
        self.source_kind = "xlsx"

    def value(self, row: dict, canonical: str):
        return row.get(canonical)

    def detected(self, kind: str) -> dict:
        return self._detected.get(kind, {})

    def data_rows(self):
        """Yield (row_number, row_dict) for each data row."""
        for i, row in enumerate(self.data_rows_list, 1):
            yield i, row


def _make_table(**kwargs):
    """Create a mock Table with sensible defaults."""
    defaults = {
        "data_rows_list": [{"folio_number": "F001", "scheme_name": "Test Fund", "aum": "100000"}],
        "missing_required": [],
        "_detected": {"folios": {"folio_number": "FOLIO NO", "scheme_name": "SCHEME NAME"}},
        "sensitive_columns": [],
        "missing_required": [],
    }
    defaults.update(kwargs)
    return MockTable(**defaults)


def test_parse_folios_unbound_local_error():
    """Test that _parse_folios initializes parsed before using it.
    
    This test would fail with UnboundLocalError on the old code
    where parsed.issues was accessed before parsed was initialized.
    """
    table = _make_table(
        sensitive_columns=["PAN"],  # This triggers the validation path
        missing_required=[],
    )
    
    # This should not raise UnboundLocalError
    result = _parse_folios(table, "test_folios.xlsx")
    
    assert isinstance(result, ParsedFile)
    assert result.kind == "folios"
    assert result.name == "test_folios.xlsx"


def test_parse_folios_missing_required_columns():
    """Test _parse_folios handles missing required columns."""
    from mfd_dashboard.ingest.service import _parse_folios, ParsedFile
    
    table = MockTable(
        missing_required=["folio_number", "scheme_name"],
    )
    
    result = _parse_folios(table, "test_missing_cols.xlsx")
    
    assert isinstance(result, ParsedFile)
    assert len(result.issues) > 0
    assert any(issue.severity == "error" for issue in result.issues)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])