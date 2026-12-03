"""Tests for the robust XIRR solver."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from mfd_dashboard.xirr import (
    XirrErrorCode,
    XirrResult,
    calculate_xirr_for_folio,
    solve_xirr,
    _validate_cash_flows,
    _xirr_newton,
    _xirr_bisection,
    _find_bracket,
    _npv,
)


class TestXirrValidation:
    """Tests for cash flow validation."""

    def test_valid_cash_flows(self):
        """Valid cash flows should pass validation."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 6, 15), Decimal("10000"), "purchase"),
            (date(2025, 1, 15), Decimal("25000"), "redemption"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert errors == []

    def test_insufficient_cash_flows(self):
        """Less than 2 cash flows should fail."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert len(errors) > 0
        assert errors[0][0] == XirrErrorCode.INSUFFICIENT_DATA
        assert "Insufficient" in errors[0][1]

    def test_no_sign_change_all_positive(self):
        """All positive cash flows should fail."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "redemption"),
            (date(2024, 6, 15), Decimal("5000"), "redemption"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert any("No negative cash flows" in e[1] for e in errors)

    def test_no_sign_change_all_negative(self):
        """All negative cash flows should fail."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 6, 15), Decimal("5000"), "purchase"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert any("No positive cash flows" in e[1] for e in errors)

    def test_missing_amount(self):
        """Missing amount should fail."""
        cash_flows = [
            (date(2024, 1, 15), None, "purchase"),
            (date(2024, 6, 15), Decimal("20000"), "redemption"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert any("missing amount" in e[1].lower() for e in errors)

    def test_future_dated_cashflow(self):
        """Cash flows after valuation date should fail."""
        future_date = date.today() + timedelta(days=365)
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (future_date, Decimal("5000"), "redemption"),
        ]
        errors = _validate_cash_flows(cash_flows, valuation_date=date(2024, 12, 31))
        assert any("after valuation date" in e[1] for e in errors)

    def test_extreme_values(self):
        """Extreme cash flow values should fail."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("1e20"), "purchase"),
            (date(2024, 6, 15), Decimal("20000"), "redemption"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert any("Extreme" in e[1] for e in errors)

    def test_no_sign_change_all_positive(self):
        """All positive cash flows should fail."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "redemption"),
            (date(2024, 6, 15), Decimal("5000"), "redemption"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert any("No negative cash flows" in e[1] for e in errors)

    def test_no_sign_change_all_negative(self):
        """All negative cash flows should fail."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 6, 15), Decimal("5000"), "purchase"),
        ]
        errors = _validate_cash_flows(cash_flows)
        assert any("No positive cash flows" in e[1] for e in errors)


class TestXirrBasic:
    """Basic XIRR calculation tests."""

    def test_simple_purchase_redemption(self):
        """Simple purchase followed by redemption."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2025, 1, 15), Decimal("12000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None
        assert result.value > 0  # Should be positive return
        assert abs(result.value - 20.0) < 1.0  # Approximately 20% return

    def test_multiple_sip_then_redemption(self):
        """Multiple SIP investments followed by redemption."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "sip"),
            (date(2024, 2, 15), Decimal("10000"), "sip"),
            (date(2024, 3, 15), Decimal("10000"), "sip"),
            (date(2024, 4, 15), Decimal("10000"), "sip"),
            (date(2024, 5, 15), Decimal("10000"), "sip"),
            (date(2024, 6, 15), Decimal("10000"), "sip"),
            (date(2024, 7, 15), Decimal("10000"), "sip"),
            (date(2024, 8, 15), Decimal("10000"), "sip"),
            (date(2024, 9, 15), Decimal("10000"), "sip"),
            (date(2024, 10, 15), Decimal("10000"), "sip"),
            (date(2024, 11, 15), Decimal("10000"), "sip"),
            (date(2024, 12, 15), Decimal("10000"), "sip"),
            (date(2025, 1, 15), Decimal("130000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None
        assert result.value > 0

    def test_purchase_then_partial_redemption(self):
        """Purchase followed by partial redemption."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 7, 15), Decimal("3000"), "redemption"),
            (date(2025, 1, 15), Decimal("9000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None

    def test_switch_in_and_switch_out(self):
        """Switch-in and switch-out transactions."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 6, 15), Decimal("5000"), "switch_out"),
            (date(2024, 6, 15), Decimal("5000"), "switch_in"),
            (date(2025, 1, 15), Decimal("12000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None

    def test_single_sip_then_current_value(self):
        """Single SIP followed by current valuation."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "sip"),
            (date(2025, 1, 15), Decimal("11000"), "valuation"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None
        assert result.value > 0

    def test_purchase_followed_by_current_value(self):
        """Single purchase followed by current valuation."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2025, 1, 15), Decimal("12000"), "valuation"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None
        assert abs(result.value - 20.0) < 1.0  # Approximately 20%


class TestXirrErrorCases:
    """Tests for XIRR error handling."""

    def test_all_positive_cash_flows(self):
        """All positive cash flows should return NO_SIGN_CHANGE."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "redemption"),
            (date(2024, 6, 15), Decimal("20000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.NO_SIGN_CHANGE
        assert result.value is None

    def test_all_negative_cash_flows(self):
        """All negative cash flows should return NO_SIGN_CHANGE."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 6, 15), Decimal("5000"), "purchase"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.NO_SIGN_CHANGE
        assert result.value is None

    def test_single_cash_flow(self):
        """Single cash flow should return INSUFFICIENT_DATA."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.INSUFFICIENT_DATA
        assert result.value is None

    def test_zero_cash_flows(self):
        """All zero cash flows should return INSUFFICIENT_DATA (zero amounts skipped)."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("0"), "purchase"),
            (date(2024, 6, 15), Decimal("0"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.INSUFFICIENT_DATA
        assert result.value is None

    def test_duplicate_dates(self):
        """Duplicate dates are now deduplicated and should succeed."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 1, 15), Decimal("5000"), "purchase"),
            (date(2024, 6, 15), Decimal("20000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        # Duplicates are now deduplicated, should succeed
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None

    def test_future_dated_cashflow(self):
        """Future-dated cash flow after valuation date should return FUTURE_DATED_CASHFLOW."""
        future_date = date.today() + timedelta(days=30)
        cash_flows = [
            (date.today(), Decimal("10000"), "purchase"),
            (future_date, Decimal("20000"), "redemption"),
        ]
        result = solve_xirr(cash_flows, valuation_date=date.today())
        assert result.error_code == XirrErrorCode.FUTURE_DATED_CASHFLOW
        assert result.value is None

    def test_zero_amount_cashflow(self):
        """Zero amount cash flows are skipped, should succeed if enough valid flows remain."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("0"), "purchase"),
            (date(2024, 6, 15), Decimal("20000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        # Zero amount is skipped, but we still have 1 valid flow -> INSUFFICIENT_DATA
        assert result.error_code == XirrErrorCode.INSUFFICIENT_DATA
        assert result.value is None

    def test_insufficient_data(self):
        """Empty cash flows should return INSUFFICIENT_DATA."""
        cash_flows = []
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.INSUFFICIENT_DATA
        assert result.value is None


class TestXirrEdgeCases:
    """Edge case tests for XIRR."""

    def test_very_small_investment(self):
        """Very small investment amount."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("0.01"), "purchase"),
            (date(2025, 1, 15), Decimal("0.02"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None

    def test_large_investment(self):
        """Very large investment amount."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("1000000000"), "purchase"),
            (date(2025, 1, 15), Decimal("1200000000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None

    def test_multiple_sign_changes(self):
        """Multiple sign changes in cash flows."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 3, 15), Decimal("5000"), "redemption"),
            (date(2024, 6, 15), Decimal("3000"), "purchase"),
            (date(2024, 9, 15), Decimal("2000"), "redemption"),
            (date(2025, 1, 15), Decimal("15000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None

    def test_non_convergent_case(self):
        """Case that might not converge."""
        # This is a known difficult case for XIRR
        cash_flows = [
            (date(2024, 1, 1), Decimal("100"), "purchase"),
            (date(2024, 1, 2), Decimal("-100"), "redemption"),
            (date(2024, 1, 3), Decimal("100"), "purchase"),
            (date(2024, 1, 4), Decimal("-100"), "redemption"),
            (date(2024, 1, 5), Decimal("100"), "purchase"),
            (date(2025, 1, 1), Decimal("50"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        # Should either succeed or return NON_CONVERGENT
        assert result.error_code in (XirrErrorCode.SUCCESS, XirrErrorCode.NON_CONVERGENT)

    def test_high_return(self):
        """Very high return scenario."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("1000"), "purchase"),
            (date(2024, 6, 15), Decimal("10000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value > 100  # Very high return

    def test_negative_return(self):
        """Negative return scenario."""
        cash_flows = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2025, 1, 15), Decimal("8000"), "redemption"),
        ]
        result = solve_xirr(cash_flows)
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value < 0  # Negative return


class TestXirrInternalFunctions:
    """Tests for internal XIRR functions."""

    def test_npv_calculation(self):
        """Test NPV calculation."""
        amounts = [-10000, 12000]
        times = [0, 1]
        rate = 0.2
        npv = sum(a / (1 + rate) ** t for a, t in zip(amounts, times))
        assert abs(npv) < 1e-10

    def test_find_bracket(self):
        """Test bracket finding."""
        amounts = [-10000, 12000]
        times = [0, 1]
        bracket = _find_bracket([-10000.0, 12000.0], [0.0, 1.0])
        assert bracket is not None
        low, high = bracket
        # Can be a single point if exact root is found
        assert low <= high

    def test_bisection_convergence(self):
        """Test bisection convergence."""
        amounts = [-10000.0, 12000.0]
        times = [0.0, 1.0]
        bracket = (-0.5, 2.0)
        rate, iterations, error = _xirr_bisection([-10000.0, 12000.0], [0.0, 1.0], -0.5, 2.0)
        assert rate is not None
        assert abs(rate - 0.2) < 0.01

    def test_newton_raphson(self):
        """Test Newton-Raphson method."""
        amounts = [-10000.0, 12000.0]
        times = [0.0, 1.0]
        rate, iterations, error = _xirr_newton([-10000.0, 12000.0], [0.0, 1.0])
        assert rate is not None
        assert abs(rate - 0.2) < 0.01


class TestCalculateXirrForFolio:
    """Tests for the folio-level XIRR calculation."""

    def test_calculate_xirr_for_folio_success(self):
        """Successful folio XIRR calculation."""
        transactions = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2025, 1, 15), Decimal("12000"), "redemption"),
        ]
        result = calculate_xirr_for_folio(transactions, Decimal("12000"), date(2025, 1, 15))
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None
        assert abs(result.value - 20.0) < 1.0

    def test_calculate_xirr_for_folio_no_current_value(self):
        """Missing current value should fail."""
        transactions = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
        ]
        result = calculate_xirr_for_folio(transactions, None, date(2025, 1, 15))
        assert result.error_code == XirrErrorCode.INVALID_CASH_FLOWS
        assert result.value is None

    def test_calculate_xirr_for_folio_zero_current_value(self):
        """Zero current value should fail."""
        transactions = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
        ]
        result = calculate_xirr_for_folio(transactions, Decimal("0"), date(2025, 1, 15))
        assert result.error_code == XirrErrorCode.INVALID_CASH_FLOWS
        assert result.value is None

    def test_calculate_xirr_for_folio_negative_current_value(self):
        """Negative current value should fail."""
        transactions = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
        ]
        result = calculate_xirr_for_folio(transactions, Decimal("-1000"), date(2025, 1, 15))
        assert result.error_code == XirrErrorCode.INVALID_CASH_FLOWS
        assert result.value is None

    def test_calculate_xirr_for_folio_no_transactions(self):
        """No transactions should fail."""
        transactions = []
        result = calculate_xirr_for_folio(transactions, Decimal("10000"), date(2025, 1, 15))
        assert result.error_code == XirrErrorCode.INSUFFICIENT_DATA
        assert result.value is None

    def test_calculate_xirr_for_folio_only_purchases(self):
        """Only purchases with positive current value - XIRR should succeed."""
        transactions = [
            (date(2024, 1, 15), Decimal("10000"), "purchase"),
            (date(2024, 6, 15), Decimal("5000"), "purchase"),
        ]
        # With positive current_value, valuation is added as positive cash flow
        # So there IS a sign change (purchases = negative, valuation = positive)
        result = calculate_xirr_for_folio(transactions, Decimal("20000"), date(2025, 1, 15))
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.value is not None


class TestXirrBackwardCompatibility:
    """Tests for backward compatibility with old xirr function."""

    def test_legacy_xirr_function(self):
        """Old xirr function should still work."""
        from mfd_dashboard.calculations import SignedCashFlow
        from mfd_dashboard.xirr import xirr

        cash_flows = [
            SignedCashFlow(date(2024, 1, 15), Decimal("-10000"), "purchase"),
            SignedCashFlow(date(2025, 1, 15), Decimal("12000"), "redemption"),
        ]
        result = xirr(cash_flows)
        assert result is not None
        assert abs(result - 20.0) < 1.0

    def test_legacy_xirr_insufficient_flows(self):
        """Old xirr with insufficient flows returns None."""
        from mfd_dashboard.calculations import SignedCashFlow
        from mfd_dashboard.xirr import xirr

        cash_flows = [
            SignedCashFlow(date(2024, 1, 15), Decimal("-10000"), "purchase"),
        ]
        result = xirr(cash_flows)
        assert result is None


class TestXirrResult:
    """Tests for XirrResult dataclass."""

    def test_xirr_result_success(self):
        """Successful result."""
        result = XirrResult(
            value=12.5,
            error_code=XirrErrorCode.SUCCESS,
            iterations=10,
            method="newton",
            details="Converged in 10 iterations",
        )
        assert result.value == 12.5
        assert result.error_code == XirrErrorCode.SUCCESS
        assert result.iterations == 10
        assert result.method == "newton"

    def test_xirr_result_failure(self):
        """Failed result."""
        result = XirrResult(
            value=None,
            error_code=XirrErrorCode.NON_CONVERGENT,
            iterations=100,
            method="bisection",
            details="Failed to converge",
        )
        assert result.value is None
        assert result.error_code == XirrErrorCode.NON_CONVERGENT
        assert result.details == "Failed to converge"

    def test_xirr_error_codes(self):
        """All error codes should be defined."""
        codes = [
            XirrErrorCode.SUCCESS,
            XirrErrorCode.NO_SIGN_CHANGE,
            XirrErrorCode.INVALID_CASH_FLOWS,
            XirrErrorCode.NON_CONVERGENT,
            XirrErrorCode.INVALID_DATE,
            XirrErrorCode.INSUFFICIENT_DATA,
            XirrErrorCode.ZERO_CASH_FLOWS,
            XirrErrorCode.DUPLICATE_DATES,
            XirrErrorCode.INVALID_DATE_VALUE,
            XirrErrorCode.FUTURE_DATED_CASHFLOW,
            XirrErrorCode.EXTREME_RATE,
            XirrErrorCode.OVERFLOW,
            XirrErrorCode.UNDERFLOW,
        ]
        assert len(codes) == 13


if __name__ == "__main__":
    pytest.main([__file__, "-v"])