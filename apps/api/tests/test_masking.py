"""Tests for sensitive data masking and pseudonymization."""

from __future__ import annotations

import os
import pytest

from mfd_dashboard.masking import (
    PseudonymMap,
    get_pseudonym_map,
    reset_pseudonym_map,
    is_sensitive_header,
    validate_import_file_headers,
    mask_api_response,
    mask_exception_message,
    SENSITIVE_OUTPUT_FIELDS,
    NEVER_STORE_FIELDS,
    ALLOWED_STORAGE_FIELDS,
    _masking_enabled,
    MASKING_CONFIG,
)
from mfd_dashboard.ingest.xlsx import Table


class DummyTable:
    """Mock table for testing header validation."""
    def __init__(self, headers: list[str]):
        self.headers = headers


@pytest.fixture(autouse=True)
def enable_masking_for_tests():
    """Re-enable masking for masking tests."""
    os.environ["MFD_DISABLE_MASKING"] = "0"
    MASKING_CONFIG["enabled"] = True
    MASKING_CONFIG["pseudonymize_in_api"] = True
    MASKING_CONFIG["pseudonymize_in_logs"] = True
    MASKING_CONFIG["mask_errors"] = True
    yield
    # Restore disabled state for other tests
    os.environ["MFD_DISABLE_MASKING"] = "1"
    MASKING_CONFIG["enabled"] = False
    MASKING_CONFIG["pseudonymize_in_api"] = False
    MASKING_CONFIG["pseudonymize_in_logs"] = False
    MASKING_CONFIG["mask_errors"] = False


class TestPseudonymMap:
    """Tests for the PseudonymMap class."""
    
    def setup_method(self):
        reset_pseudonym_map()
    
    def test_client_name_pseudonymization(self):
        """Same client name always maps to same pseudonym."""
        pm = PseudonymMap()
        name1 = pm.get_client_name("Rajesh Kumar Sharma")
        name2 = pm.get_client_name("Rajesh Kumar Sharma")
        name3 = pm.get_client_name("Priya Singh")
        
        assert name1 == name2
        assert name1 != name3
        assert name1 == "CLIENT_001"
        assert name3 == "CLIENT_002"
    
    def test_folio_number_pseudonymization(self):
        """Same folio number always maps to same pseudonym."""
        pm = PseudonymMap()
        folio1 = pm.get_folio_number("1234567890")
        folio2 = pm.get_folio_number("1234567890")
        folio3 = pm.get_folio_number("0987654321")
        
        assert folio1 == folio2
        assert folio1 != folio3
        assert folio1 == "FOLIO_****7890"
        assert folio3 == "FOLIO_****4321"
    
    def test_short_folio_number_pseudonymization(self):
        """Short folio numbers get sequential pseudonyms."""
        pm = PseudonymMap()
        folio1 = pm.get_folio_number("F001")
        folio2 = pm.get_folio_number("F001")
        folio3 = pm.get_folio_number("F002")
        
        assert folio1 == folio2
        assert folio1 != folio3
        assert folio1 == "FOLIO_001"
        assert folio3 == "FOLIO_002"
    
    def test_client_code_pseudonymization(self):
        """Same client code always maps to same pseudonym."""
        pm = PseudonymMap()
        code1 = pm.get_client_code("IWELL123")
        code2 = pm.get_client_code("IWELL123")
        code3 = pm.get_client_code("APP456")
        
        assert code1 == code2
        assert code1 != code3
        assert code1 == "CODE_001"
        assert code3 == "CODE_002"
    
    def test_none_handling(self):
        """None values return None."""
        pm = PseudonymMap()
        assert pm.get_client_name(None) is None
        assert pm.get_folio_number(None) is None
        assert pm.get_client_code(None) is None


class TestSensitiveHeaderDetection:
    """Tests for sensitive header detection."""
    
    def test_pan_detection(self):
        """PAN and variants are detected."""
        assert is_sensitive_header("PAN")
        assert is_sensitive_header("PAN No")
        assert is_sensitive_header("PAN Number")
        assert is_sensitive_header("Permanent Account Number")
    
    def test_aadhaar_detection(self):
        """Aadhaar and variants are detected."""
        assert is_sensitive_header("Aadhaar")
        assert is_sensitive_header("Aadhar")
        assert is_sensitive_header("Aadhaar No")
        assert is_sensitive_header("Aadhaar Number")
    
    def test_contact_detection(self):
        """Contact fields are detected."""
        assert is_sensitive_header("Email")
        assert is_sensitive_header("Email ID")
        assert is_sensitive_header("Mobile")
        assert is_sensitive_header("Mobile No")
        assert is_sensitive_header("Phone")
        assert is_sensitive_header("Phone Number")
        assert is_sensitive_header("Contact")
    
    def test_bank_detection(self):
        """Bank fields are detected."""
        assert is_sensitive_header("Bank Account")
        assert is_sensitive_header("IFSC")
        assert is_sensitive_header("MICR")
    
    def test_kyc_detection(self):
        """KYC fields are detected."""
        assert is_sensitive_header("KYC")
        assert is_sensitive_header("KYC Status")
    
    def test_address_detection(self):
        """Address fields are detected."""
        assert is_sensitive_header("Address")
        assert is_sensitive_header("Residential Address")
    
    def test_nominee_detection(self):
        """Nominee fields are detected."""
        assert is_sensitive_header("Nominee")
        assert is_sensitive_header("Nominee Name")
    
    def test_safe_fields_not_detected(self):
        """Normal financial fields are not flagged."""
        assert not is_sensitive_header("Scheme Name")
        assert not is_sensitive_header("Folio No")
        assert not is_sensitive_header("Units")
        assert not is_sensitive_header("NAV")
        assert not is_sensitive_header("Amount")
        assert not is_sensitive_header("Transaction Date")
        assert not is_sensitive_header("IWELL CODE")
        assert not is_sensitive_header("APP CODE")


class TestHeaderValidation:
    """Tests for import file header validation."""
    
    def test_expected_sensitive_column_allowed(self):
        """PAN is explicitly allowed in InvestWell exports."""
        table = DummyTable(["IWELL CODE", "NAME", "PAN", "EMAIL"])
        violations = validate_import_file_headers(table, "clients")
        # PAN is in allowed list, EMAIL is not
        assert len(violations) == 1
        assert "EMAIL" in violations[0]
    
    def test_unexpected_sensitive_column_blocked(self):
        """Unexpected sensitive columns are flagged."""
        table = DummyTable(["IWELL CODE", "NAME", "BANK ACCOUNT", "MOBILE NO"])
        violations = validate_import_file_headers(table, "clients")
        assert len(violations) == 2
        assert "BANK ACCOUNT" in violations[0]
        assert "MOBILE NO" in violations[1]
    
    def test_no_sensitive_columns_passes(self):
        """Files with only whitelisted columns pass."""
        table = DummyTable(["IWELL CODE", "NAME", "FOLIO NO", "SCHEME NAME", "UNITS", "AUM"])
        violations = validate_import_file_headers(table, "folios")
        assert len(violations) == 0


class TestExceptionMasking:
    """Tests for exception message masking."""
    
    def test_pan_masked_in_error(self):
        """PAN numbers are masked in error messages."""
        msg = "Invalid PAN AAAAA9999A found in row 5"
        masked = mask_exception_message(msg)
        assert "AAAAA9999A" not in masked
        assert "PAN_****" in masked
    
    def test_aadhaar_masked_in_error(self):
        """Aadhaar numbers are masked in error messages."""
        msg = "Aadhaar 1234 5678 9012 is invalid"
        masked = mask_exception_message(msg)
        assert "1234 5678 9012" not in masked
        assert "AADHAAR_****" in masked
    
    def test_phone_masked_in_error(self):
        """Phone numbers are masked in error messages."""
        msg = "Contact 9876543210 not found"
        masked = mask_exception_message(msg)
        assert "9876543210" not in masked
        assert "PHONE_****" in masked
    
    def test_email_masked_in_error(self):
        """Email addresses are masked in error messages."""
        msg = "Send to user@example.com failed"
        masked = mask_exception_message(msg)
        assert "user@example.com" not in masked
        assert "EMAIL_****" in masked


@pytest.mark.usefixtures("enable_masking_for_tests")
class TestAPIResponseMasking:
    """Tests for API response masking."""
    
    def setup_method(self):
        reset_pseudonym_map()
    
    def test_client_name_masked_in_response(self):
        """Client names are pseudonymized in API responses."""
        data = {
            "client_name": "Rajesh Kumar Sharma",
            "folio_number": "1234567890",
            "current_value": 100000,
            "nested": {
                "client_name": "Priya Singh",
                "folio_number": "0987654321"
            }
        }
        masked = mask_api_response(data)
        
        assert masked["client_name"] == "CLIENT_001"
        assert masked["folio_number"] == "FOLIO_****7890"
        assert masked["current_value"] == 100000  # Not sensitive
        assert masked["nested"]["client_name"] == "CLIENT_002"
        assert masked["nested"]["folio_number"] == "FOLIO_****4321"
    
    def test_client_code_masked_in_response(self):
        """Client codes are pseudonymized in API responses."""
        data = {
            "iwell_code": "IWELL123",
            "app_code": "APP456",
            "iwell_code_2": "IWELL789",
        }
        masked = mask_api_response(data)
        
        assert masked["iwell_code"] == "CODE_001"
        assert masked["app_code"] == "CODE_002"
        assert masked["iwell_code_2"] == "CODE_003"
    
    def test_dedupe_key_masked(self):
        """Dedupe keys are masked."""
        data = {
            "dedupe_key": "client123|folio456|scheme789"
        }
        masked = mask_api_response(data)
        
        assert masked["dedupe_key"].startswith("DEDUP_")
        assert "client123" not in masked["dedupe_key"]
    
    def test_list_masking(self):
        """Lists of objects are masked."""
        data = {
            "clients": [
                {"name": "Rajesh", "folio_number": "1111111111"},
                {"name": "Priya", "folio_number": "2222222222"},
            ]
        }
        masked = mask_api_response(data)
        
        assert masked["clients"][0]["name"] == "CLIENT_001"
        assert masked["clients"][1]["name"] == "CLIENT_002"
        assert masked["clients"][0]["folio_number"] == "FOLIO_****1111"
        assert masked["clients"][1]["folio_number"] == "FOLIO_****2222"
    
    def test_consistent_pseudonyms_within_response(self):
        """Same real identifier maps to same pseudonym within a response."""
        data = {
            "clients": [
                {"name": "Rajesh", "folio_number": "1111111111"},
                {"name": "Rajesh", "folio_number": "2222222222"},  # Same name
            ]
        }
        masked = mask_api_response(data)
        
        assert masked["clients"][0]["name"] == masked["clients"][1]["name"]
        assert masked["clients"][0]["folio_number"] != masked["clients"][1]["folio_number"]


class TestFieldClassification:
    """Tests for field classification constants."""
    
    def test_sensitive_output_fields_defined(self):
        """SENSITIVE_OUTPUT_FIELDS contains expected fields."""
        assert "client_name" in SENSITIVE_OUTPUT_FIELDS
        assert "folio_number" in SENSITIVE_OUTPUT_FIELDS
        assert "iwell_code" in SENSITIVE_OUTPUT_FIELDS
        assert "app_code" in SENSITIVE_OUTPUT_FIELDS
    
    def test_never_store_fields_defined(self):
        """NEVER_STORE_FIELDS contains sensitive PII."""
        assert "pan" in NEVER_STORE_FIELDS
        assert "aadhaar" in NEVER_STORE_FIELDS
        assert "email" in NEVER_STORE_FIELDS
        assert "mobile" in NEVER_STORE_FIELDS
        assert "bank_account" in NEVER_STORE_FIELDS
    
    def test_allowed_storage_fields_defined(self):
        """ALLOWED_STORAGE_FIELDS contains whitelisted fields."""
        assert "name" in ALLOWED_STORAGE_FIELDS
        assert "folio_number" in ALLOWED_STORAGE_FIELDS
        assert "scheme_name" in ALLOWED_STORAGE_FIELDS
        assert "units" in ALLOWED_STORAGE_FIELDS
        assert "amount" in ALLOWED_STORAGE_FIELDS


if __name__ == "__main__":
    pytest.main([__file__, "-v"])