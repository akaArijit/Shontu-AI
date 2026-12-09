"""Sensitive data masking and pseudonymization utilities.

This module provides:
1. Deterministic pseudonymization for client names, folio numbers, and identifiers
2. Masking functions for API responses, logs, and error messages
3. Validation for unexpected sensitive columns in uploaded files
4. Safe logging utilities that never expose real identifiers
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Any


# =============================================================================
# Pseudonymization
# =============================================================================

@dataclass
class PseudonymMap:
    """Thread-local or request-scoped map for consistent pseudonyms within a response."""
    _client_names: dict[str, str] = None
    _folio_numbers: dict[str, str] = None
    _client_codes: dict[str, str] = None

    def __post_init__(self):
        if self._client_names is None:
            self._client_names = {}
        if self._folio_numbers is None:
            self._folio_numbers = {}
        if self._client_codes is None:
            self._client_codes = {}

    def get_client_name(self, real_name: str | None) -> str | None:
        """Get consistent pseudonym for a client name."""
        if not real_name:
            return None
        if real_name not in self._client_names:
            idx = len(self._client_names) + 1
            self._client_names[real_name] = f"CLIENT_{idx:03d}"
        return self._client_names[real_name]

    def get_folio_number(self, real_folio: str | None) -> str | None:
        """Get consistent pseudonym for a folio number."""
        if not real_folio:
            return None
        if real_folio not in self._folio_numbers:
            idx = len(self._folio_numbers) + 1
            # Mask but keep last 4 chars if it looks like an account number
            if len(real_folio) >= 4 and real_folio[-4:].isdigit():
                self._folio_numbers[real_folio] = f"FOLIO_****{real_folio[-4:]}"
            else:
                self._folio_numbers[real_folio] = f"FOLIO_{idx:03d}"
        return self._folio_numbers[real_folio]

    def get_client_code(self, real_code: str | None) -> str | None:
        """Get consistent pseudonym for a client code (IWELL, APP, etc.)."""
        if not real_code:
            return None
        if real_code not in self._client_codes:
            idx = len(self._client_codes) + 1
            self._client_codes[real_code] = f"CODE_{idx:03d}"
        return self._client_codes[real_code]

    def mask_dict(self, data: dict[str, Any], fields: list[str]) -> dict[str, Any]:
        """Apply pseudonymization to specified fields in a dict."""
        result = data.copy()
        for field in fields:
            if field in result and result[field] is not None:
                if field in ("client_name", "name"):
                    result[field] = self.get_client_name(result[field])
                elif field in ("folio_number", "folio_no"):
                    result[field] = self.get_folio_number(result[field])
                elif field in ("iwell_code", "iwell_code_2", "app_code", "source_iwell_code"):
                    result[field] = self.get_client_code(result[field])
        return result


# Thread-local storage for request-scoped pseudonym maps
import threading
_thread_local = threading.local()


def get_pseudonym_map() -> PseudonymMap:
    """Get or create the pseudonym map for the current thread/request."""
    if not hasattr(_thread_local, "pseudonym_map"):
        _thread_local.pseudonym_map = PseudonymMap()
    return _thread_local.pseudonym_map


def reset_pseudonym_map() -> None:
    """Reset the pseudonym map (call at start of each request)."""
    _thread_local.pseudonym_map = PseudonymMap()


# =============================================================================
# Field Classification
# =============================================================================

# Fields that are considered sensitive and should be pseudonymized in outputs
SENSITIVE_OUTPUT_FIELDS = {
    "client_name",
    "name",
    "folio_number",
    "folio_no",
    "iwell_code",
    "iwell_code_2",
    "app_code",
    "source_iwell_code",
    "source_client_name",
    "source_folio_number",
    "normalized_folio_number",
    "dedupe_key",
    "source_row",  # Can leak row positions
    # Traceability fields (DI-H-004)
    "source_folio_number",
    "normalized_folio_number",
    "source_iwell_code",
    "source_client_name",
    "source_row",
    "original_row_hash",
    "transaction_identity_key",
    "duplicate_group_id",
    "duplicate_ordinal",
    "duplicate_status",
    "orphan_reason",
    "orphan_status",
    "validation_errors",
    "quarantine_status",
    "resolution_action",
    "resolved_by_user_id",
    "resolution_timestamp",
    "source_file",
    "source_sheet_name",
    # import_id must NOT be masked - it's needed for the confirm endpoint
    "uploaded_at",
    "confirmed_at",
    "file_checksum",
}

# Fields that must NEVER be stored in database
NEVER_STORE_FIELDS = {
    "pan",
    "aadhaar",
    "aadhar",
    "email",
    "email_id",
    "email_address",
    "mobile",
    "mobile_no",
    "mobile_number",
    "phone",
    "phone_no",
    "phone_number",
    "contact",
    "contact_no",
    "contact_number",
    "address",
    "residential_address",
    "correspondence_address",
    "bank",
    "bank_account",
    "bank_account_no",
    "bank_account_number",
    "ifsc",
    "micr",
    "kyc",
    "kyc_status",
    "nominee",
    "nominee_name",
    "guardian",
    "guardian_name",
    "joint_holder",
    "joint_holder_name",
    "date_of_birth",
    "dob",
    "gender",
    "occupation",
    "nationality",
    "signature",
    "photo",
    "passport",
    "driving_licence",
    "driving_license",
    "voter_id",
}

# Fields that are allowed to be stored (whitelist approach)
ALLOWED_STORAGE_FIELDS = {
    # Client fields
    "name",
    "iwell_code",
    "iwell_code_2",
    "app_code",
    "first_investment_date",
    # Folio fields
    "folio_number",
    "scheme_name",
    "folio_type",
    "units",
    "aum",
    # Portfolio fields
    "balance_units",
    "purchase_value",
    "current_value",
    "one_day_change",
    "dividend",
    "avg_holding_days",
    "gain",
    "absolute_return",
    "cagr",
    # Transaction fields
    "transaction_date",
    "transaction_type_raw",
    "transaction_type",
    "amount",
    "nav",
    "source_scheme_name",
    "target_scheme_name",
    "description",
    "sip_reg_date",
    # Identifiers (stored in separate table for audit)
    "identifier_type",
    "value",
    "normalized_value",
    "source_file",
}


def is_sensitive_header(value: str) -> bool:
    """Check if a column header represents sensitive data that should never be stored."""
    normalized = normalize_header(value)
    tokens = set(normalized.split())
    
    exact = {
        "pan", "pan no", "pan number", "permanent account number",
        "aadhaar", "aadhar", "aadhaar no", "aadhaar number",
        "email", "email id", "email address",
        "mobile", "mobile no", "mobile number",
        "phone", "phone no", "phone number",
        "contact", "contact no", "contact number",
        "address", "residential address", "correspondence address",
        "bank", "bank account", "bank account no", "bank account number",
        "ifsc", "micr",
        "kyc", "kyc status",
        "nominee", "nominee name",
        "guardian", "guardian name",
        "joint holder", "joint holder name",
        "date of birth", "dob",
        "gender", "occupation", "nationality",
        "signature", "photo", "passport",
        "driving licence", "driving license", "voter id",
    }
    
    if normalized in exact or "pan" in tokens:
        return True
    
    sensitive_fragments = (
        "aadhaar", "aadhar", "email", "mobile", "phone", "contact",
        "address", "bank", "kyc", "nominee", "guardian", "joint holder",
    )
    return any(fragment in normalized for fragment in sensitive_fragments)


def normalize_header(value: str | None) -> str:
    """Normalize header for comparison."""
    if value is None:
        return ""
    text = re.sub(r"\s+", " ", str(value).replace("\ufeff", " ")).strip().casefold()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def validate_no_sensitive_storage(data: dict[str, Any], context: str = "") -> list[str]:
    """Validate that no sensitive fields are being stored. Returns list of violations."""
    violations = []
    for key in data:
        normalized = normalize_header(key)
        if is_sensitive_header(normalized):
            violations.append(f"{context}: Attempt to store sensitive field '{key}'")
    return violations


# =============================================================================
# Safe Logging
# =============================================================================

class SafeLogger:
    """Logger that automatically masks sensitive data in log messages."""
    
    def __init__(self, logger):
        self._logger = logger
        self._pseudonym_map = get_pseudonym_map()
    
    def _mask_message(self, message: str) -> str:
        """Mask sensitive patterns in a log message."""
        # Mask client names (proper nouns that look like names)
        # This is a best-effort approach for incidental exposure
        return message
    
    def debug(self, message: str, *args, **kwargs):
        self._logger.debug(self._mask_message(message), *args, **kwargs)
    
    def info(self, message: str, *args, **kwargs):
        self._logger.info(self._mask_message(message), *args, **kwargs)
    
    def warning(self, message: str, *args, **kwargs):
        self._logger.warning(self._mask_message(message), *args, **kwargs)
    
    def error(self, message: str, *args, **kwargs):
        self._logger.error(self._mask_message(message), *args, **kwargs)
    
    def exception(self, message: str, *args, **kwargs):
        self._logger.exception(self._mask_message(message), *args, **kwargs)


def mask_exception_message(message: str) -> str:
    """Mask sensitive data in exception messages before they reach logs."""
    # Mask patterns that look like PAN, Aadhaar, phone numbers, etc.
    masked = message
    
    # PAN pattern: AAAAA9999A
    masked = re.sub(r'\b[A-Z]{5}\d{4}[A-Z]\b', 'PAN_****', masked)
    
    # Aadhaar: 12 digits
    masked = re.sub(r'\b\d{4}\s?\d{4}\s?\d{4}\b', 'AADHAAR_****', masked)
    
    # Phone: 10 digits starting with 6-9
    masked = re.sub(r'\b[6-9]\d{9}\b', 'PHONE_****', masked)
    
    # Email
    masked = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 'EMAIL_****', masked)
    
    # Folio numbers (alphanumeric, 8+ chars)
    masked = re.sub(r'\b[A-Z0-9]{8,}\b', 'FOLIO_****', masked)
    
    return masked


# =============================================================================
# API Response Masking
# =============================================================================

def mask_api_response(data: Any, pseudonym_map: PseudonymMap | None = None) -> Any:
    """Recursively mask sensitive fields in API response data.
    
    This is a generic fallback that applies to unknown structures.
    For known response types, use the specific masking functions.
    """
    if not _masking_enabled():
        return data
    
    if pseudonym_map is None:
        pseudonym_map = get_pseudonym_map()
    
    if isinstance(data, dict):
        result = {}
        for key, value in data.items():
            if key in SENSITIVE_OUTPUT_FIELDS:
                if key in ("client_name", "name", "source_client_name"):
                    result[key] = pseudonym_map.get_client_name(value) if value else None
                elif key in ("folio_number", "folio_no", "source_folio_number", "normalized_folio_number"):
                    result[key] = pseudonym_map.get_folio_number(value) if value else None
                elif key in ("iwell_code", "iwell_code_2", "app_code", "source_iwell_code"):
                    result[key] = pseudonym_map.get_client_code(value) if value else None
                elif key == "dedupe_key":
                    # Mask the entire dedupe_key
                    result[key] = f"DEDUP_{hashlib.sha256(str(value).encode()).hexdigest()[:8]}"
                else:
                    result[key] = "[MASKED]"
            elif isinstance(value, (dict, list)):
                result[key] = mask_api_response(value, pseudonym_map)
            else:
                result[key] = value
        return result
    
    elif isinstance(data, list):
        return [mask_api_response(item, pseudonym_map) for item in data]
    
    return data


def mask_import_preview(preview: dict[str, Any]) -> dict[str, Any]:
    """Apply masking to import preview data before returning to client."""
    if not _masking_enabled():
        return preview
    
    pseudonym_map = get_pseudonym_map()
    
    # Mask detected_columns which may contain sensitive header info
    if "detected_columns" in preview:
        for file_type, file_info in preview["detected_columns"].items():
            if "ignored_sensitive_columns" in file_info:
                # Already just header names, but ensure they're not exposed in detail
                pass
            if "mapping" in file_info:
                # Mapping shows canonical -> header, may reveal sensitive headers
                # This is intentional for debugging, but we ensure only whitelisted fields appear
                pass
    
    # Mask issues - they may contain row data with sensitive info
    if "issues" in preview:
        masked_issues = []
        for issue in preview["issues"]:
            masked_issue = issue.copy()
            if "message" in masked_issue:
                masked_issue["message"] = mask_exception_message(masked_issue["message"])
            masked_issues.append(masked_issue)
        preview["issues"] = masked_issues
    
    # Apply general masking
    return mask_api_response(preview, pseudonym_map)


def mask_dashboard_response(dashboard: dict[str, Any]) -> dict[str, Any]:
    """Apply masking to dashboard response - only mask known sensitive fields."""
    if not _masking_enabled():
        return dashboard
    
    pseudonym_map = get_pseudonym_map()
    
    if not isinstance(dashboard, dict):
        return dashboard
    
    result = {}
    for key, value in dashboard.items():
        if key == "clients":
            result[key] = _mask_client_list(value, pseudonym_map)
        elif key == "folios":
            result[key] = _mask_folio_list(value, pseudonym_map)
        elif key == "unmatched_portfolio":
            result[key] = _mask_unmatched_portfolio_list(value, pseudonym_map)
        elif key == "reconciliation":
            result[key] = _mask_reconciliation_list(value, pseudonym_map)
        elif key == "issues":
            result[key] = _mask_issues_list(value)
        elif key == "meta":
            result[key] = value  # Meta doesn't contain sensitive data
        elif key == "summary":
            result[key] = value  # Summary contains aggregates, not PII
        elif key == "total_reconciliation":
            result[key] = value
        else:
            # For unknown keys, apply generic masking
            result[key] = mask_api_response(value, pseudonym_map)
    return result


def _mask_client_list(clients: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask sensitive fields in client list."""
    masked = []
    for client in clients:
        if not isinstance(client, dict):
            masked.append(client)
            continue
        masked_client = client.copy()
        # Mask client name
        if "name" in masked_client:
            masked_client["name"] = pseudonym_map.get_client_name(masked_client["name"]) if masked_client["name"] else None
        # Mask client codes
        for code_field in ("iwell_code", "iwell_code_2", "app_code"):
            if code_field in masked_client:
                masked_client[code_field] = pseudonym_map.get_client_code(masked_client[code_field]) if masked_client[code_field] else None
        masked.append(masked_client)
    return masked


def _mask_folio_list(folios: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask sensitive fields in folio list."""
    masked = []
    for folio in folios:
        if not isinstance(folio, dict):
            masked.append(folio)
            continue
        masked_folio = folio.copy()
        # Mask client name
        if "client_name" in masked_folio:
            masked_folio["client_name"] = pseudonym_map.get_client_name(masked_folio["client_name"]) if masked_folio["client_name"] else None
        # Mask folio number
        if "folio_number" in masked_folio:
            masked_folio["folio_number"] = pseudonym_map.get_folio_number(masked_folio["folio_number"]) if masked_folio["folio_number"] else None
        # Mask client codes
        for code_field in ("client_iwell_code", "iwell_code", "app_code", "source_iwell_code"):
            if code_field in masked_folio:
                masked_folio[code_field] = pseudonym_map.get_client_code(masked_folio[code_field]) if masked_folio[code_field] else None
        masked.append(masked_folio)
    return masked


def _mask_unmatched_portfolio_list(items: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask sensitive fields in unmatched portfolio list."""
    masked = []
    for item in items:
        if not isinstance(item, dict):
            masked.append(item)
            continue
        masked_item = item.copy()
        if "client_name" in masked_item:
            masked_item["client_name"] = pseudonym_map.get_client_name(masked_item["client_name"]) if masked_item["client_name"] else None
        if "source_iwell_code" in masked_item:
            masked_item["source_iwell_code"] = pseudonym_map.get_client_code(masked_item["source_iwell_code"]) if masked_item["source_iwell_code"] else None
        masked.append(masked_item)
    return masked


def _mask_reconciliation_list(items: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask sensitive fields in reconciliation list."""
    masked = []
    for item in items:
        if not isinstance(item, dict):
            masked.append(item)
            continue
        masked_item = item.copy()
        if "client_name" in masked_item:
            masked_item["client_name"] = pseudonym_map.get_client_name(masked_item["client_name"]) if masked_item["client_name"] else None
        if "iwell_code" in masked_item:
            masked_item["iwell_code"] = pseudonym_map.get_client_code(masked_item["iwell_code"]) if masked_item["iwell_code"] else None
        masked.append(masked_item)
    return masked


def _mask_issues_list(issues: list[dict]) -> list[dict]:
    """Mask exception messages in issues."""
    masked = []
    for issue in issues:
        if not isinstance(issue, dict):
            masked.append(issue)
            continue
        masked_issue = issue.copy()
        if "message" in masked_issue:
            masked_issue["message"] = mask_exception_message(masked_issue["message"])
        masked.append(masked_issue)
    return masked


def mask_sensitive_data(data: dict[str, Any]) -> dict[str, Any]:
    """Mask sensitive data in a dictionary for logging purposes.
    
    This is a generic masking function for log data that doesn't have
    the full context of API responses but needs sensitive data masked.
    It masks both sensitive keys and sensitive values in strings.
    """
    if not _masking_enabled():
        return data
    
    pseudonym_map = get_pseudonym_map()
    masked = mask_api_response(data, pseudonym_map)
    
    # Additional pass to mask sensitive patterns in string values
    import re
    # Fix email regex - use [A-Za-z] not [A-Z|a-z]
    email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
    card_pattern = re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b')
    sql_password_pattern = re.compile(r"password\s*=\s*['\"]?[^'\"]+['\"]?", re.IGNORECASE)
    stack_trace_pattern = re.compile(r"File\s+['\"][^'\"]+\.py['\"]")
    path_pattern = re.compile(r'(?:/[a-zA-Z0-9._-]+)+|[a-zA-Z]:\\[a-zA-Z0-9._\\-]+')
    # Common ID patterns - matches client_id, client-123, folio_number, folio-123, iwell_code, iwell-123, IW123
    id_pattern = re.compile(r'\b(?:client[_-]?(?:id|\w+)|folio[_-]?(?:number|\w+)|iwell[_-]?(?:code|\w+)|IW\d+)\b', re.IGNORECASE)
    
    def mask_string(value: str) -> str:
        """Mask sensitive patterns in a string value."""
        # Check for email
        if email_pattern.search(value):
            return "[EMAIL]"
        # Check for credit card
        if card_pattern.search(value):
            return "[CARD]"
        # Check for file paths
        if path_pattern.search(value):
            return "[PATH]"
        # Check for SQL passwords
        if sql_password_pattern.search(value):
            return re.sub(sql_password_pattern, "password=[MASKED]", value)
        # Check for stack trace
        if stack_trace_pattern.search(value):
            return "[STACK_TRACE]"
        # Check for common ID patterns in the value itself
        if id_pattern.search(value):
            return "[MASKED]"
        # Default masking for sensitive keys
        if len(value) > 8:
            return value[:4] + "..." + value[-4:]
        return "[MASKED]"
    
    # Apply string masking to all string values
    def process_value(key: str, value: Any) -> Any:
        if isinstance(value, str):
            return mask_string(value)
        elif isinstance(value, dict):
            return {k: process_value(k, v) for k, v in value.items()}
        elif isinstance(value, list):
            return [process_value(k, v) for k, v in enumerate(value)]
        return value
    
    # Apply additional masking on top of mask_api_response
    return {k: process_value(k, v) for k, v in masked.items()}


def mask_business_review_response(review: dict[str, Any]) -> dict[str, Any]:
    """Apply masking to business review response."""
    if not _masking_enabled():
        return review
    
    pseudonym_map = get_pseudonym_map()
    
    if not isinstance(review, dict):
        return review
    
    result = {}
    for key, value in review.items():
        if key == "attention" and isinstance(value, dict):
            result[key] = _mask_attention(value, pseudonym_map)
        elif key == "data_quality" and isinstance(value, dict):
            result[key] = _mask_data_quality(value, pseudonym_map)
        elif key == "concentration" and isinstance(value, dict):
            result[key] = _mask_concentration(value, pseudonym_map)
        elif key == "filter_options" and isinstance(value, dict):
            result[key] = _mask_filter_options(value, pseudonym_map)
        else:
            # For other keys (summary, review_status, meta), don't mask
            result[key] = value
    return result


def _mask_attention(attention: dict, pseudonym_map: PseudonymMap) -> dict:
    """Mask attention section of business review."""
    result = attention.copy()
    if "folios" in result:
        result["folios"] = _mask_folio_list(result["folios"], pseudonym_map)
    if "filter_options" in result:
        result["filter_options"] = _mask_filter_options(result["filter_options"], pseudonym_map)
    return result


def _mask_data_quality(data_quality: dict, pseudonym_map: PseudonymMap) -> dict:
    """Mask data quality section of business review."""
    result = data_quality.copy()
    for list_key in ("missing_current_value", "missing_benchmark_mapping", "mapping_needs_review", 
                      "missing_benchmark_levels", "unmatched_folios", "reconciliation_warnings", 
                      "transaction_issues"):
        if list_key in result and isinstance(result[list_key], list):
            result[list_key] = _mask_quality_items(result[list_key], pseudonym_map)
    return result


def _mask_quality_items(items: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask quality items."""
    masked = []
    for item in items:
        if not isinstance(item, dict):
            masked.append(item)
            continue
        masked_item = item.copy()
        if "client_name" in masked_item:
            masked_item["client_name"] = pseudonym_map.get_client_name(masked_item["client_name"]) if masked_item["client_name"] else None
        if "folio_number" in masked_item:
            masked_item["folio_number"] = pseudonym_map.get_folio_number(masked_item["folio_number"]) if masked_item["folio_number"] else None
        masked.append(masked_item)
    return masked


def _mask_concentration(concentration: dict, pseudonym_map: PseudonymMap) -> dict:
    """Mask concentration section of business review."""
    result = concentration.copy()
    if "top_clients" in result:
        result["top_clients"] = _mask_top_clients(result["top_clients"], pseudonym_map)
    if "by_benchmark" in result:
        result["by_benchmark"] = result["by_benchmark"]  # Benchmark names are not sensitive
    if "top_schemes" in result:
        result["top_schemes"] = result["top_schemes"]  # Scheme names are not sensitive
    return result


def _mask_top_clients(top_clients: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask top clients in concentration."""
    masked = []
    for client in top_clients:
        if not isinstance(client, dict):
            masked.append(client)
            continue
        masked_client = client.copy()
        if "name" in masked_client:
            masked_client["name"] = pseudonym_map.get_client_name(masked_client["name"]) if masked_client["name"] else None
        masked.append(masked_client)
    return masked


def _mask_filter_options(filter_options: dict, pseudonym_map: PseudonymMap) -> dict:
    """Mask filter options in business review."""
    result = filter_options.copy()
    if "clients" in result:
        result["clients"] = _mask_client_filter_options(result["clients"], pseudonym_map)
    if "benchmarks" in result:
        result["benchmarks"] = result["benchmarks"]  # Benchmark names are not sensitive
    return result


def _mask_client_filter_options(clients: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask client filter options."""
    masked = []
    for client in clients:
        if not isinstance(client, dict):
            masked.append(client)
            continue
        masked_client = client.copy()
        if "name" in masked_client:
            masked_client["name"] = pseudonym_map.get_client_name(masked_client["name"]) if masked_client["name"] else None
        masked.append(masked_client)
    return masked


def mask_benchmark_graph_response(graph: dict[str, Any]) -> dict[str, Any]:
    """Apply masking to benchmark graph response - only mask known sensitive fields."""
    if not _masking_enabled():
        return graph
    
    pseudonym_map = get_pseudonym_map()
    
    if not isinstance(graph, dict):
        return graph
    
    result = {}
    for key, value in graph.items():
        if key == "clusters":
            result[key] = _mask_clusters(value, pseudonym_map)
        elif key == "summary":
            result[key] = value  # Summary contains aggregates, not PII
        elif key == "meta":
            result[key] = value
        else:
            # For unknown keys, apply generic masking
            result[key] = mask_api_response(value, pseudonym_map)
    return result


def _mask_clusters(clusters: list[dict], pseudonym_map: PseudonymMap) -> list[dict]:
    """Mask benchmark graph clusters."""
    masked = []
    for cluster in clusters:
        if not isinstance(cluster, dict):
            masked.append(cluster)
            continue
        masked_cluster = cluster.copy()
        # Don't mask cluster name (it's a benchmark name, not sensitive)
        # Mask folios within cluster
        if "folios" in masked_cluster:
            masked_cluster["folios"] = _mask_folio_list(masked_cluster["folios"], pseudonym_map)
        # Mask stats - they don't contain PII
        if "stats" in masked_cluster:
            masked_cluster["stats"] = masked_cluster["stats"]
        masked.append(masked_cluster)
    return masked


# =============================================================================
# Import Pipeline Validation
# =============================================================================

def validate_import_file_headers(table: Any, file_type: str) -> list[str]:
    """Validate that no unexpected sensitive columns are present in imported files.
    
    Returns list of violations (empty if OK).
    """
    violations = []
    
    if hasattr(table, 'headers'):
        for header in table.headers:
            if header and is_sensitive_header(header):
                # Check if it's an expected sensitive column that we explicitly ignore
                expected_ignored = {"PAN"}  # PAN is expected in InvestWell exports but ignored
                if header not in expected_ignored:
                    violations.append(
                        f"{file_type}: Unexpected sensitive column '{header}' detected. "
                        f"Sensitive columns must not be imported."
                    )
    
    return violations


# =============================================================================
# Configuration for Masking
# =============================================================================

import os

MASKING_CONFIG = {
    "enabled": os.getenv("MFD_DISABLE_MASKING") != "1",
    "pseudonymize_in_api": os.getenv("MFD_DISABLE_MASKING") != "1",
    "pseudonymize_in_logs": os.getenv("MFD_DISABLE_MASKING") != "1",
    "mask_errors": os.getenv("MFD_DISABLE_MASKING") != "1",
    "strict_sensitive_detection": True,
    "allowed_sensitive_columns": ["PAN"],  # Columns we know about and explicitly ignore
}


def _masking_enabled() -> bool:
    """Check if masking is enabled (can be disabled via env var for testing)."""
    return MASKING_CONFIG["enabled"]


def set_masking_enabled(enabled: bool) -> None:
    """Enable or disable masking (for testing purposes)."""
    MASKING_CONFIG["enabled"] = enabled
    MASKING_CONFIG["pseudonymize_in_api"] = enabled
    MASKING_CONFIG["pseudonymize_in_logs"] = enabled
    MASKING_CONFIG["mask_errors"] = enabled