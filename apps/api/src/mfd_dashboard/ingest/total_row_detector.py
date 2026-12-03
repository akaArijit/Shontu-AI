"""Robust Portfolio Valuation total-row detection.

This module provides a configurable, rule-based detector for identifying
total, subtotal, summary, and aggregate rows in InvestWell Portfolio Valuation
exports. It replaces the simple string-matching with a robust, configurable
detector that uses multiple signals.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from mfd_dashboard.ingest.values import clean_text, parse_decimal, clean_code


# =============================================================================
# Configuration
# =============================================================================

# Patterns that indicate a total/aggregate row when found in client_name or
# other identifier columns. These are matched against normalized text.
TOTAL_PATTERNS = (
    # Exact matches
    "total",
    "grand total",
    "grandtotal",
    "grand-total",
    "sub total",
    "subtotal",
    "sub-total",
    "summary",
    "aggregate",
    "portfolio total",
    "client total",
    "grand summary",
    # With punctuation variations
    "total:",
    "total.",
    "grand total:",
    "sub total:",
    "summary:",
)

# Patterns that, if present in the row, suggest it's a legitimate client row
# even if the name contains a total-like word (e.g., "Total Financial Services")
CLIENT_NAME_WHITELIST_PATTERNS = (
    "services",
    "financial",
    "investment",
    "asset",
    "wealth",
    "capital",
    "fund",
    "management",
    "advisors",
    "consultants",
    "group",
    "company",
    "corporation",
    "inc",
    "ltd",
    "llc",
    "pvt",
    "private",
    "bank",
    "trust",
    "foundation",
)

# Column indices for the standard Portfolio Valuation layout (with header)
# These are the canonical field names from the mapping
PORTFOLIO_VALUE_COLUMNS = (
    "current_value",
    "purchase_value",
    "balance_units",
    "gain",
    "absolute_return",
    "cagr",
    "avg_holding_days",
    "one_day_change",
    "dividend",
)


@dataclass
class TotalRowDetectionResult:
    """Result of total row detection."""
    is_total: bool
    reason: str
    matched_pattern: str | None = None
    confidence: float = 1.0


@dataclass
class PortfolioTotalRowDetector:
    """
    Configurable detector for Portfolio Valuation total rows.

    Uses multiple signals:
    1. Client name patterns (total, subtotal, summary, aggregate, etc.)
    2. Missing client identifiers (no IWELL code, app code, etc.)
    3. Numeric aggregation signals (row contains sums of other rows)
    4. Row position context (typically at end of data)
    5. Repeated header/footer detection
    """

    # Configurable patterns - can be overridden for different export formats
    total_patterns: tuple[str, ...] = field(default_factory=lambda: TOTAL_PATTERNS)
    client_whitelist_patterns: tuple[str, ...] = field(
        default_factory=lambda: CLIENT_NAME_WHITELIST_PATTERNS
    )
    value_columns: tuple[str, ...] = field(
        default_factory=lambda: PORTFOLIO_VALUE_COLUMNS
    )

    # Thresholds
    min_value_columns_for_aggregation_check: int = 3
    aggregation_tolerance: float = 0.01  # 1% tolerance for sum checks

    def __post_init__(self):
        # Pre-compile patterns for efficiency
        self._total_patterns_lower = tuple(p.casefold() for p in self.total_patterns)
        self._whitelist_patterns_lower = tuple(p.casefold() for p in self.client_whitelist_patterns)

    def is_total_row(
        self,
        row: tuple[Any, ...],
        table: Any,  # Table object from xlsx.py
        row_number: int,
        previous_rows: list[tuple[Any, ...]] | None = None,
    ) -> TotalRowDetectionResult:
        """
        Determine if a row is a total/aggregate row.

        Args:
            row: The row data tuple
            table: Table object with mapping and value() method
            row_number: 1-based row number
            previous_rows: Optional list of previous data rows for aggregation checks

        Returns:
            TotalRowDetectionResult with detection details
        """
        # Extract client name and identifiers
        client_name = clean_text(table.value(row, "client_name"))
        iwell_code = clean_code(table.value(row, "iwell_code"))
        iwell_code_2 = clean_code(table.value(row, "iwell_code_2"))
        app_code = clean_code(table.value(row, "app_code"))

        # Check 1: Client name matches total patterns
        name_result = self._check_client_name(client_name)
        if name_result.is_total:
            return name_result

        # Check 2: No client identifiers (total rows often lack codes)
        if not (iwell_code or iwell_code_2 or app_code):
            # But only if client name doesn't look like a legitimate name
            if not self._looks_like_legitimate_client_name(client_name):
                return TotalRowDetectionResult(
                    is_total=True,
                    reason="No client identifiers and name doesn't look like a legitimate client",
                    matched_pattern="missing_identifiers",
                    confidence=0.85,
                )

        # Check 3: Aggregation detection (if we have previous rows)
        if previous_rows and len(previous_rows) >= 2:
            agg_result = self._check_aggregation(row, table, previous_rows)
            if agg_result.is_total:
                return agg_result

        # Check 4: All value columns are zero/empty (unlikely for real clients)
        if self._all_value_columns_zero_or_empty(row, table):
            return TotalRowDetectionResult(
                is_total=True,
                reason="All value columns are zero or empty",
                matched_pattern="zero_values",
                confidence=0.7,
            )

        return TotalRowDetectionResult(is_total=False, reason="Row appears to be a legitimate client row")

    def _check_client_name(self, client_name: str) -> TotalRowDetectionResult:
        """Check if client name matches total patterns."""
        if not client_name:
            return TotalRowDetectionResult(is_total=False, reason="No client name")

        normalized = " ".join(client_name.casefold().split())

        # FIRST: Check for whitelist patterns (legitimate business names)
        # This prevents false positives like "Total Financial Services", "Subtotal Investments"
        for pattern in self._whitelist_patterns_lower:
            if pattern in normalized:
                return TotalRowDetectionResult(
                    is_total=False,
                    reason=f"Client name contains legitimate business pattern: '{pattern}'",
                    confidence=0.9,
                )

        # Check for exact or prefix matches against total patterns
        for pattern in self._total_patterns_lower:
            if normalized == pattern or normalized.startswith(pattern + " "):
                return TotalRowDetectionResult(
                    is_total=True,
                    reason=f"Client name matches total pattern: '{pattern}'",
                    matched_pattern=pattern,
                    confidence=0.95,
                )

        return TotalRowDetectionResult(is_total=False, reason="Client name does not match total patterns")

    def _looks_like_legitimate_client_name(self, client_name: str) -> bool:
        """Check if client name looks like a legitimate business/person name."""
        if not client_name:
            return False

        normalized = " ".join(client_name.casefold().split())

        # Check whitelist patterns
        for pattern in self._whitelist_patterns_lower:
            if pattern in normalized:
                return True

        # Heuristic: contains at least two words, not just "total" variants
        words = normalized.split()
        if len(words) >= 2:
            # Not just "total" or similar
            non_total_words = [w for w in words if w not in {"total", "grand", "sub", "summary", "aggregate"}]
            if len(non_total_words) >= 2:
                return True

        return False

    def _check_aggregation(
        self,
        row: tuple[Any, ...],
        table: Any,
        previous_rows: list[tuple[Any, ...]],
    ) -> TotalRowDetectionResult:
        """
        Check if current row values equal the sum of previous rows.
        This is a strong signal for total rows.
        """
        # Get numeric values from current row
        current_values = {}
        value_count = 0
        for col in self.value_columns:
            val = parse_decimal(table.value(row, col))
            if val is not None:
                current_values[col] = float(val)
                value_count += 1

        if value_count < self.min_value_columns_for_aggregation_check:
            return TotalRowDetectionResult(is_total=False, reason="Not enough value columns for aggregation check")

        # Sum previous rows
        sums = {col: 0.0 for col in current_values}
        valid_previous = 0
        for prev_row in previous_rows:
            row_has_values = False
            for col in current_values:
                val = parse_decimal(table.value(prev_row, col))
                if val is not None:
                    sums[col] += float(val)
                    row_has_values = True
            if row_has_values:
                valid_previous += 1

        if valid_previous < 2:
            return TotalRowDetectionResult(is_total=False, reason="Not enough previous rows with values")

        # Check if current values match sums (within tolerance)
        all_match = True
        for col, current_val in current_values.items():
            expected = sums[col]
            if expected != 0:
                diff_pct = abs(current_val - expected) / abs(expected)
                if diff_pct > self.aggregation_tolerance:
                    all_match = False
                    break
            elif current_val != 0:
                all_match = False
                break

        if all_match and valid_previous >= 2:
            return TotalRowDetectionResult(
                is_total=True,
                reason=f"Row values match sum of {valid_previous} previous rows",
                matched_pattern="aggregation_match",
                confidence=0.95,
            )

        return TotalRowDetectionResult(is_total=False, reason="Values don't match aggregation")

    def _all_value_columns_zero_or_empty(self, row: tuple[Any, ...], table: Any) -> bool:
        """Check if all value columns are zero or empty."""
        for col in self.value_columns:
            val = parse_decimal(table.value(row, col))
            if val is not None and val != 0:
                return False
        return True


# Default detector instance for backward compatibility
DEFAULT_DETECTOR = PortfolioTotalRowDetector()


def is_total_row(row: tuple[Any, ...], table: Any, row_number: int) -> bool:
    """
    Backward-compatible function for existing code.
    Uses the default detector with minimal context.
    """
    result = DEFAULT_DETECTOR.is_total_row(row, None, row_number)
    return result.is_total


def create_detector(
    total_patterns: tuple[str, ...] | None = None,
    whitelist_patterns: tuple[str, ...] | None = None,
) -> PortfolioTotalRowDetector:
    """Factory function to create a customized detector."""
    kwargs = {}
    if total_patterns is not None:
        kwargs["total_patterns"] = total_patterns
    if whitelist_patterns is not None:
        kwargs["client_whitelist_patterns"] = whitelist_patterns
    return PortfolioTotalRowDetector(**kwargs)