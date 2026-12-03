#!/usr/bin/env python
"""
Validation-only script for InvestWell complete transaction export.
Runs all validation checks WITHOUT importing or modifying any data.

Usage:
    python validate_transaction_export.py <path_to_transaction_export.xlsx|csv>

Requirements:
- File must be XLSX or CSV
- Must contain required transaction columns
- Does NOT import, preview, or modify any data
"""

import sys
import os
import csv
import json
import re
import math
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from collections import defaultdict, Counter

try:
    import openpyxl
except ImportError:
    openpyxl = None


# ============================================================
# UTILITY FUNCTIONS (from importer's values.py)
# ============================================================

_MISSING_MARKERS = {
    "-",
    "--",
    "na",
    "n/a",
    "nil",
    "none",
    "not available",
    "notapplicable",
    "null",
}

def parse_decimal(value):
    """Parse Indian-formatted money/unit strings without guessing."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float, Decimal)):
        try:
            number = Decimal(str(value))
        except InvalidOperation:
            return None
        if not number.is_finite():
            return None
        return number

    text = clean_text(value)
    if not text or text.casefold().replace(" ", "") in _MISSING_MARKERS:
        return None

    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1]

    for token in ("\u20b9", "Rs.", "Rs", "INR", ",", " ", "\u00a0"):
        text = text.replace(token, "")

    if text.endswith("%"):
        text = text[:-1]

    try:
        number = Decimal(text)
    except InvalidOperation:
        return None

    if not number.is_finite():
        return None
    return -number if negative else number


# ============================================================
# CONFIGURATION - Based on importer's actual config (investwell_columns.yaml)
# ============================================================

# Required columns (importer requires these)
REQUIRED_COLUMNS = {
    "folio_number": ["folio no", "folio number", "folio", "folio id", "account number", "account no"],
    "scheme_name": ["scheme name", "scheme", "fund name", "mutual fund name", "product name"],
    "transaction_date": ["transaction date", "txn date", "date", "trade date"],
    "txn_type": ["txn type", "transaction type", "type"],
    "amount": ["total amount", "amount", "value", "transaction amount", "purchase amount", "redemption amount"],
    "units": ["units", "quantity"],
    "nav": ["nav", "price", "nav applicable", "rate"],
}

# Optional columns with importer-supported aliases
OPTIONAL_COLUMNS = {
    "description": ["txn description", "transaction description", "description", "remarks"],
    "source_scheme_name": ["source scheme name", "from scheme", "source scheme"],
    "target_scheme_name": ["target scheme name", "to scheme", "target scheme"],
    "sip_reg_date": ["sip reg date", "sip registration date"],
    "client_name": ["applicant", "client name", "name", "client", "investor name"],
    "iwell_code": ["iwell code", "iwellcode", "iwell code no", "iwellcode no", "iwell id"],
    "iwell_code_2": ["iwell code 2", "iwell code2", "iwellcode2", "iwell code ii"],
    "app_code": ["app code", "appcode", "app code no", "application code"],
    "source_scheme_name": ["source scheme name", "from scheme", "source scheme"],
    "target_scheme_name": ["target scheme name", "to scheme", "target scheme"],
    "sip_reg_date": ["sip reg date", "sip registration date"],
    "client_name": ["applicant", "client name", "name", "client", "investor name"],
    "iwell_code": ["iwell code", "iwellcode", "iwell code no", "iwellcode no", "iwell id"],
    "iwell_code_2": ["iwell code 2", "iwell code2", "iwellcode2", "iwell code ii"],
    "app_code": ["app code", "appcode", "app code no", "application code"],
    "source_scheme_name": ["source scheme name", "from scheme", "source scheme"],
    "target_scheme_name": ["target scheme name", "to scheme", "target scheme"],
    "sip_reg_date": ["sip reg date", "sip registration date"],
    "client_name": ["applicant", "client name", "name", "client", "investor name"],
    "iwell_code": ["iwell code", "iwellcode", "iwell code no", "iwellcode no", "iwell id"],
    "iwell_code_2": ["iwell code 2", "iwell code2", "iwellcode2", "iwell code ii"],
    "app_code": ["app code", "appcode", "app code no", "application code"],
    "source_scheme_name": ["source scheme name", "from scheme", "source scheme"],
    "target_scheme_name": ["target scheme name", "to scheme", "target scheme"],
    "sip_reg_date": ["sip reg date", "sip registration date"],
}

# Fields NOT required (derived internally or not transaction fields)
DERIVED_FIELDS = {
    "source_folio_number": "Derived internally from folio_number",
    "normalized_folio_number": "Derived internally from folio_number",
    "source_iwell_code": "Not a transaction field; uses iwell_code",
    "source_client_name": "Not a transaction field; uses client_name (alias: APPLICANT)",
}

TRANSACTION_TYPE_MAP = {
    "sip": ["sip", "systematic", "installment", "instalment", "instalments", "installments"],
    "purchase": ["purchase", "subscription", "subscribe", "fresh", "additional", "lumpsum", "lump sum", "investment", "invest", "buy", "bought", "allotment"],
    "switch_in": ["switch in", "stp in", "inward"],
    "switch_out": ["switch out", "stp out", "outward"],
    "redemption": ["redemption", "redeem", "redeemed", "repurchase", "withdrawal", "swp", "sell", "sold", "systematic withdrawal"],
}

VALID_TYPES = {"purchase", "sip", "switch_in", "switch_out", "redemption"}

EXPECTED_FOLIO_COUNT = 2015
CURRENT_TRANSACTION_COUNT = 288
CURRENT_IMPORT_ID = "05b403be803f471799044a3bf08dd488"


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

_SPACE_RE = re.compile(r"\s+")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")
_MISSING_MARKERS = {
    "-",
    "--",
    "na",
    "n/a",
    "nil",
    "none",
    "not available",
    "notapplicable",
    "null",
}

def clean_text(value):
    """Clean text value for processing."""
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    return _SPACE_RE.sub(" ", str(value).replace("\ufeff", " ")).strip()


def normalize_header(header):
    """Normalize header for case-insensitive matching."""
    if header is None:
        return ""
    text = str(header).strip().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split()).strip()


def parse_date_value(value):
    """Parse date from various formats."""
    if value is None or value == "":
        return None, "missing"
    if isinstance(value, (date, datetime)):
        return value.date() if isinstance(value, datetime) else value, "ok"
    text = str(value).strip()
    if not text:
        return None, "missing"
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d-%b-%Y", "%d %b %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date(), "ok"
        except ValueError:
            continue
    return None, "invalid"


def normalize_header(header):
    """Normalize header for case-insensitive matching."""
    if header is None:
        return ""
    text = str(header).strip().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split()).strip()


def parse_date_value(value):
    """Parse date from various formats."""
    if value is None or value == "":
        return None, "missing"
    if isinstance(value, (date, datetime)):
        return value.date() if isinstance(value, datetime) else value, "ok"
    text = str(value).strip()
    if not text:
        return None, "missing"
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d-%b-%Y", "%d %b %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date(), "ok"
        except ValueError:
            continue
    return None, "invalid"


def classify_transaction(raw_type):
    """Classify raw transaction type to canonical type."""
    if not raw_type:
        return "unknown"
    normalized = normalize_header(raw_type)
    for canonical, aliases in TRANSACTION_TYPE_MAP.items():
        for alias in aliases:
            if alias in normalized:
                return canonical
    return "unknown"


def normalize_header(header):
    """Normalize header for case-insensitive matching."""
    if header is None:
        return ""
    text = str(header).strip().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split()).strip()


def parse_date_value(value):
    """Parse date from various formats."""
    if value is None or value == "":
        return None, "missing"
    if isinstance(value, (date, datetime)):
        return value.date() if isinstance(value, datetime) else value, "ok"
    text = str(value).strip()
    if not text:
        return None, "missing"
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d-%b-%Y", "%d %b %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date(), "ok"
        except ValueError:
            continue
    return None, "invalid"


def classify_transaction(raw_type):
    """Classify raw transaction type to canonical type."""
    if not raw_type:
        return "unknown"
    normalized = normalize_header(raw_type)
    for canonical, aliases in TRANSACTION_TYPE_MAP.items():
        for alias in aliases:
            if alias in normalized:
                return canonical
    return "unknown"


def read_file(filepath):
    """Read XLSX or CSV file and return list of dict rows."""
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    suffix = filepath.suffix.lower()
    rows = []

    if suffix == ".csv":
        # Try UTF-8 with BOM first, then CP1252
        for encoding in ("utf-8-sig", "cp1252"):
            try:
                with open(filepath, "r", encoding=encoding, newline="") as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
                    break
            except UnicodeDecodeError:
                continue
        if not rows:
            raise ValueError(f"Could not decode CSV: {filepath}")

    elif suffix in (".xlsx", ".xlsm"):
        if openpyxl is None:
            raise ImportError("openpyxl required for XLSX files. Install: pip install openpyxl")
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
        ws = wb.active
        headers = None
        for row in ws.iter_rows(values_only=True):
            if headers is None:
                headers = [str(c).strip() if c is not None else "" for c in row]
                continue
            row_dict = dict(zip(headers, row))
            rows.append(row_dict)
        wb.close()

    else:
        raise ValueError(f"Unsupported file format: {suffix}. Use XLSX or CSV.")

    return rows


# ============================================================
# VALIDATION FUNCTIONS
# ============================================================

class ValidationReport:
    def __init__(self, filepath):
        self.filepath = filepath
        self.rows = []
        self.headers = []
        self.errors = []
        self.warnings = []
        self.info = []

        # Stats
        self.total_rows = 0
        self.distinct_folios = set()
        self.distinct_schemes = set()
        self.distinct_clients = set()
        self.transaction_types = Counter()
        self.raw_types = Counter()
        self.unknown_types = []
        self.invalid_dates = []
        self.financial_issues = []
        self.duplicate_exact = 0
        self.duplicate_business = []
        self.scheme_mismatches = []
        self.client_folio_mismatches = []
        self.folios_with_transactions = set()
        self.folios_in_db = set()
        self.schemes_in_db = set()
        self.folios_in_db = set()

    def add_error(self, msg, row_num=None, row=None):
        self.errors.append({"row": row_num, "message": msg, "row_data": row})

    def add_warning(self, msg, row_num=None):
        self.warnings.append({"row": row_num, "message": msg})

    def add_info(self, msg):
        self.info.append(msg)

    def to_dict(self):
        return {
            "file": self.filepath,
            "total_rows": self.total_rows,
            "distinct_folios": len(self.distinct_folios),
            "distinct_schemes": len(self.distinct_schemes),
            "distinct_clients": len(self.distinct_clients),
            "transaction_type_counts": dict(self.transaction_types),
            "raw_type_counts": dict(self.raw_types),
            "errors_count": len(self.errors),
            "warnings_count": len(self.warnings),
            "unknown_types": list(set(self.unknown_types))[:20],
            "invalid_dates_count": len(self.invalid_dates),
            "financial_issues_count": len(self.financial_issues),
            "exact_duplicates": self.duplicate_exact,
            "business_key_duplicates": len(self.duplicate_business),
            "scheme_mismatches_count": len(self.scheme_mismatches),
            "client_folio_mismatches_count": len(self.client_folio_mismatches),
            "folios_covered": len(self.folios_with_transactions),
            "folios_missing": EXPECTED_FOLIO_COUNT - len(self.folios_with_transactions),
            "estimated_insufficient_history_reduction": self._estimate_reduction(),
        }

    def _estimate_reduction(self):
        # Rough estimate based on folios covered
        covered = len(self.folios_with_transactions)
        current_insufficient = 1420
        # Rough estimate: each folio with transactions may resolve ~1 insufficient history
        return min(current_insufficient, covered)


def validate_file(filepath):
    """Run all validation checks on the transaction export file."""
    print(f"Loading file: {filepath}")
    rows = read_file(filepath)
    print(f"Loaded {len(rows)} rows")

    if not rows:
        raise ValueError("No data rows found in file")

    # Detect headers
    headers = list(rows[0].keys()) if rows else []
    print(f"Columns found: {len(headers)}")
    for h in headers:
        print(f"  - {h}")

    # Normalize headers for matching
    header_map = {normalize_header(h): h for h in headers}

    # Check required columns using importer's actual aliases
    print("\n=== COLUMN VALIDATION ===")
    missing_cols = []
    for canonical, aliases in REQUIRED_COLUMNS.items():
        found = False
        for alias in aliases:
            if normalize_header(alias) in header_map:
                found = True
                break
        if not found:
            missing_cols.append(canonical)
            print(f"  [MISSING] {canonical}")
        else:
            print(f"  [FOUND] {canonical}")

    if missing_cols:
        print(f"\n[MISSING REQUIRED COLUMNS] {missing_cols}")
        return None

    print("[OK] All required columns present")

    # Initialize report
    report = ValidationReport(filepath)
    report.filepath = filepath

    # Folio scheme mapping from DB (for validation)
    folio_scheme_map = {}
    folio_client_map = {}
    # Use absolute path to backup folios.csv
    backup_folios_path = Path(__file__).parent / "backups" / "pre_import_backup_20261128_004959" / "folios.csv"
    try:
        with open(backup_folios_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                folio_num = row.get("folio_number", "")
                scheme = row.get("scheme_name", "")
                client = row.get("source_client_name", "")
                if folio_num:
                    folio_scheme_map[folio_num] = scheme
                    if client:
                        folio_client_map[folio_num] = client
    except Exception as e:
        print(f"Warning: Could not load folio mapping: {e}")

    # Helper to get value by canonical field name using importer aliases
    def get_val(row, canonical):
        """Get value from row using importer's canonical field name and its aliases."""
        aliases = REQUIRED_COLUMNS.get(canonical, []) + OPTIONAL_COLUMNS.get(canonical, [])
        if not aliases:
            return ""
        for alias in aliases:
            norm_alias = normalize_header(alias)
            if norm_alias in header_map:
                return row.get(header_map[norm_alias], "")
        return ""

    # Exact duplicate detection
    seen_exact = set()

    # Business key duplicate detection
    business_keys = defaultdict(list)

    # Folio scheme mapping from DB (for validation)
    folio_scheme_map = {}
    folio_client_map = {}
    # Use absolute path to backup folios.csv
    backup_folios_path = Path(__file__).parent / "backups" / "pre_import_backup_20261128_004959" / "folios.csv"
    try:
        with open(backup_folios_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                folio_num = row.get("folio_number", "")
                scheme = row.get("scheme_name", "")
                client = row.get("source_client_name", "")
                if folio_num:
                    folio_scheme_map[folio_num] = scheme
                    if client:
                        folio_client_map[folio_num] = client
    except Exception as e:
        print(f"Warning: Could not load folio mapping: {e}")

    # Process each row
    exact_rows_seen = set()
    business_keys = defaultdict(list)

    for row_num, row in enumerate(rows, start=1):
        report.total_rows += 1
        if row_num % 5000 == 0:
            print(f"  Processed {row_num} rows...")

        # Skip blank rows
        if not any(str(v).strip() for v in row.values()):
            continue

        # Extract values using importer's canonical field names
        def get_val(row, canonical):
            """Get value from row using importer's canonical field name and its aliases."""
            aliases = REQUIRED_COLUMNS.get(canonical, []) + OPTIONAL_COLUMNS.get(canonical, [])
            if not aliases:
                return ""
            for alias in aliases:
                norm_alias = normalize_header(alias)
                if norm_alias in header_map:
                    return row.get(header_map[norm_alias], "")
            return ""

        folio_num = get_val(row, "folio_number")
        scheme_name = get_val(row, "scheme_name")
        raw_date = get_val(row, "transaction_date")
        raw_type = get_val(row, "txn_type")
        amount_str = get_val(row, "amount")
        units_str = get_val(row, "units")
        nav_str = get_val(row, "nav")
        raw_type = get_val(row, "txn_type")
        description = get_val(row, "description")
        source_scheme = get_val(row, "source_scheme_name")
        target_scheme = get_val(row, "target_scheme_name")

        # Track folios
        if folio_num:
            report.distinct_folios.add(folio_num)
            report.folios_with_transactions.add(folio_num)

        if scheme_name:
            report.distinct_schemes.add(scheme_name)

        # Client tracking
        client_name = get_val(row, "client_name")
        if client_name:
            report.distinct_clients.add(client_name)

        # Transaction type classification
        classified = classify_transaction(raw_type)
        report.transaction_types[classified] += 1
        report.raw_types[raw_type] += 1

        if classified == "unknown" and raw_type:
            report.unknown_types.append((raw_type, row_num))

        # Date validation
        parsed_date, date_status = parse_date_value(raw_date)
        if date_status != "ok":
            report.invalid_dates.append({"row": row_num, "raw": raw_date, "status": date_status})
            report.add_error(f"Invalid date: {raw_date}", row_num)

        # Financial validation
        amount = parse_decimal(amount_str) if amount_str else None
        units = parse_decimal(units_str) if units_str else None
        nav = parse_decimal(nav_str) if nav_str else None

        if amount is None:
            report.financial_issues.append({"row": row_num, "issue": "missing_amount", "value": amount_str})
        elif amount <= 0:
            report.financial_issues.append({"row": row_num, "issue": "non_positive_amount", "value": str(amount)})

        if units is None:
            report.financial_issues.append({"row": row_num, "issue": "missing_units", "value": units_str})
        elif units <= 0:
            report.financial_issues.append({"row": row_num, "issue": "non_positive_units", "value": str(units)})

        if nav is None:
            report.financial_issues.append({"row": row_num, "issue": "missing_nav", "value": nav_str})
        elif nav <= 0:
            report.financial_issues.append({"row": row_num, "issue": "non_positive_nav", "value": str(nav)})

        # Amount/Units/NAV consistency check
        if amount and units and nav:
            expected = units * nav
            diff = abs(amount - expected) / max(abs(amount), 0.01)
            if diff > 0.02:  # 2% tolerance
                report.financial_issues.append({
                    "row": row_num,
                    "issue": "amount_units_nav_inconsistent",
                    "amount": str(amount),
                    "expected": str(expected),
                    "diff_pct": round(diff * 100, 2)
                })

        # Duplicate detection
        # Exact duplicate
        row_key = tuple(str(v).strip().casefold() for v in row.values())
        if row_key in exact_rows_seen:
            report.duplicate_exact += 1
            report.add_warning(f"Exact duplicate row", row_num)
        else:
            exact_rows_seen.add(row_key)

        # Business key duplicate
        biz_key = (folio_num, scheme_name, str(parsed_date) if parsed_date else "", classified, str(amount), str(units), str(nav))
        if biz_key in business_keys:
            report.duplicate_business.append({"row": row_num, "key": biz_key, "first_row": business_keys[biz_key]})
        else:
            business_keys[biz_key] = row_num

        # Scheme validation against DB
        if folio_num in folio_scheme_map:
            expected_scheme = folio_scheme_map[folio_num]
            if scheme_name and expected_scheme and scheme_name != expected_scheme:
                report.scheme_mismatches.append({
                    "row": row_num,
                    "folio": folio_num,
                    "expected": expected_scheme,
                    "actual": scheme_name
                })

        # Client validation
        if folio_num in folio_client_map:
            expected_client = folio_client_map[folio_num]
            actual_client = get_val(row, "client_name")
            if expected_client and actual_client and expected_client != actual_client:
                report.client_folio_mismatches.append({
                    "row": row_num,
                    "folio": folio_num,
                    "expected_client": expected_client,
                    "actual_client": actual_client
                })

    return report


def print_validation_report(report):
    """Print formatted validation report."""
    print("\n" + "="*70)
    print("VALIDATION REPORT")
    print("="*70)

    summary = report.to_dict()

    print(f"\nFile: {report.filepath}")
    print(f"Total rows processed: {summary['total_rows']}")
    print(f"Distinct folios in file: {summary['distinct_folios']}")
    print(f"Distinct schemes: {summary['distinct_schemes']}")
    print(f"Distinct clients: {summary['distinct_clients']}")

    print(f"\n--- Transaction Types ---")
    for t, c in summary['transaction_type_counts'].items():
        print(f"  {t}: {c}")

    print(f"\n--- Raw Types (top 10) ---")
    for t, c in list(summary['raw_type_counts'].items())[:10]:
        print(f"  {t}: {c}")

    print(f"\n--- VALIDATION RESULTS ---")
    print(f"Errors: {summary['errors_count']}")
    print(f"Warnings: {summary['warnings_count']}")

    if summary['errors_count'] > 0:
        print(f"\n[FAIL] ERRORS (first 10):")
        for e in summary['errors'][:10]:
            print(f"  Row {e['row']}: {e['message']}")

    if summary['warnings_count'] > 0:
        print(f"\n[WARN] WARNINGS (first 10):")
        for w in summary['warnings'][:10]:
            print(f"  Row {w['row']}: {w['message']}")

    if summary['unknown_types']:
        print(f"\n[UNKNOWN] UNKNOWN TRANSACTION TYPES:")
        for t in summary['unknown_types']:
            print(f"  - {t}")

    if summary['invalid_dates_count'] > 0:
        print(f"\n[DATE] INVALID DATES: {summary['invalid_dates_count']}")

    if summary['financial_issues_count'] > 0:
        print(f"\n[MONEY] FINANCIAL ISSUES: {summary['financial_issues_count']}")
        for fi in summary['financial_issues'][:10]:
            print(f"  Row {fi['row']}: {fi['issue']} = {fi['value']}")

    if summary['exact_duplicates'] > 0:
        print(f"\n[DUP] EXACT DUPLICATES: {summary['exact_duplicates']}")

    if summary['business_key_duplicates'] > 0:
        print(f"\n[DUP] BUSINESS-KEY DUPLICATES: {summary['business_key_duplicates']}")

    if summary['scheme_mismatches_count'] > 0:
        print(f"\n[SCHEME] SCHEME MISMATCHES: {summary['scheme_mismatches_count']}")

    if summary['client_folio_mismatches_count'] > 0:
        print(f"\n[CLIENT] CLIENT-FOLIO MISMATCHES: {summary['client_folio_mismatches_count']}")

    print(f"\n--- COVERAGE ---")
    print(f"Folios with transactions in file: {summary['folios_covered']}")
    print(f"Folios in DB: {EXPECTED_FOLIO_COUNT}")
    print(f"Folios without transactions: {summary['folios_missing']}")

    print(f"\n--- ESTIMATED INSUFFICIENT HISTORY REDUCTION ---")
    print(f"Current Insufficient History: {1420}")
    print(f"Estimated reduction: {summary['estimated_insufficient_history_reduction']}")
    print(f"Projected remaining: {1420 - summary['estimated_insufficient_history_reduction']}")

    # GO/NO-GO
    print(f"\n{'='*50}")
    print("GO / NO-GO DECISION")
    print("="*50)

    go_criteria = [
        ("File format valid", True, True),
        ("Required columns present", True, True),
        ("Folio coverage >= 1800", len(report.distinct_folios) >= 1800, True),
        ("Exact duplicates = 0", report.duplicate_exact == 0, True),
        ("Unknown types = 0", len(set(report.unknown_types)) == 0, True),
        ("Invalid dates = 0", summary['invalid_dates_count'] == 0, True),
        ("Financial issues = 0", summary['financial_issues_count'] == 0, True),
        ("Scheme mismatches = 0", summary['scheme_mismatches_count'] == 0, True),
        ("Client-folio mismatches = 0", summary['client_folio_mismatches_count'] == 0, True),
        ("Insufficient History < 50", (1420 - summary['estimated_insufficient_history_reduction']) < 50, True),
    ]

    all_pass = True
    for desc, condition, expected in go_criteria:
        status = "[PASS]" if condition else "[FAIL]"
        print(f"  {desc}: {status}")
        if not condition:
            all_pass = False

    print(f"\n{'='*50}")
    if all_pass:
        print("[OK] GO - Validation PASSED. Ready for import preview.")
    else:
        print("[FAIL] NO-GO - Validation FAILED. Fix issues before import.")

    return all_pass


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_transaction_export.py <path_to_file.xlsx|csv>")
        sys.exit(1)

    filepath = sys.argv[1]
    if not Path(filepath).exists():
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    try:
        report = validate_file(filepath)
        if report:
            passed = print_validation_report(report)
            sys.exit(0 if passed else 1)
        else:
            sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()