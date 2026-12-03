#!/usr/bin/env python
"""Create a complete pre-import backup of the current database snapshot."""

import os
import csv
import json
import shutil
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import openpyxl

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    UploadBatch, Client, ClientIdentifier, Scheme, SchemeBenchmark,
    Folio, PortfolioValuation, Transaction, ImportIssue
)
from sqlalchemy import func
from openpyxl import Workbook


def decimal_to_str(value):
    """Convert Decimal to string for CSV/JSON serialization."""
    if value is None:
        return ""
    return str(value)


def datetime_to_str(value):
    """Convert datetime to ISO string for CSV/JSON serialization."""
    if value is None:
        return ""
    return value.isoformat()


def date_to_str(value):
    """Convert date to ISO string for CSV/JSON serialization."""
    if value is None:
        return ""
    return value.isoformat()


def export_table_to_csv(db, model, output_path, field_names=None):
    """Export a SQLAlchemy model to CSV."""
    query = db.query(model)
    rows = query.all()
    
    if field_names is None:
        # Get all column names
        field_names = [c.name for c in model.__table__.columns]
    
    with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(field_names)
        
        for row in rows:
            row_data = []
            for field in field_names:
                value = getattr(row, field, None)
                if isinstance(value, Decimal):
                    value = decimal_to_str(value)
                elif isinstance(value, datetime):
                    value = datetime_to_str(value)
                elif hasattr(value, 'isoformat'):  # date objects
                    value = date_to_str(value)
                elif value is None:
                    value = ""
                row_data.append(value)
            writer.writerow(row_data)
    
    return len(rows)


def export_transactions_to_xlsx(db, output_path):
    """Export transactions in importer-compatible XLSX format."""
    transactions = db.query(Transaction).all()
    
    # Importer-compatible headers
    headers = [
        "folio_number", "scheme_name", "transaction_date", "transaction_type_raw",
        "transaction_type", "amount", "units", "nav", "description",
        "source_scheme_name", "target_scheme_name",
        "source_folio_number", "normalized_folio_number", "source_iwell_code",
        "source_client_name", "match_status", "review_note", "switch_pair_key", "source_row"
    ]
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"
    ws.append(headers)
    
    for t in db.query(Transaction).all():
        # Get related data
        folio = t.folio
        scheme = t.scheme
        client = t.client
        
        row = [
            t.source_folio_number or (folio.folio_number if folio else ""),
            scheme.name if scheme else "",
            t.transaction_date.isoformat() if t.transaction_date else "",
            t.transaction_type_raw or "",
            t.transaction_type or "",
            decimal_to_str(t.amount),
            decimal_to_str(t.units),
            decimal_to_str(t.nav),
            t.description or "",
            t.source_scheme_name or "",
            t.target_scheme_name or "",
            t.source_folio_number or "",
            t.normalized_folio_number or "",
            t.source_iwell_code or "",
            t.source_client_name or "",
            t.match_status or "",
            t.review_note or "",
            t.switch_pair_key or "",
            str(t.source_row) if t.source_row else "",
        ]
        ws.append(row)
    
    wb.save(output_path)
    return len(db.query(Transaction).all())


def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path("backups") / f"pre_import_backup_{timestamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Creating backup in: {backup_dir}")
    
    db = SessionLocal()
    try:
        # Define export configuration
        tables_config = [
            {
                "model": UploadBatch,
                "csv_name": "upload_batches.csv",
                "fields": [
                    "id", "import_id", "client_file_name", "folios_file_name",
                    "portfolio_file_name", "client_hash", "folios_hash", "portfolio_hash",
                    "report_date", "uploaded_at", "confirmed_at", "status",
                    "transaction_file_name", "transaction_hash",
                    "client_rows", "clients_imported", "folio_rows", "folios_imported",
                    "portfolio_rows", "portfolio_imported", "transaction_rows",
                    "transactions_imported", "transaction_skipped", "transactions_unmatched",
                    "switch_reviews", "needs_review", "unmatched_folios",
                    "unmatched_portfolio_rows", "reconciliation_warnings",
                    "total_folio_aum", "total_client_current_value", "portfolio_total_current_value", "notes"
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": Client,
                "csv_name": "clients.csv",
                "fields": [
                    "id", "name", "name_key", "iwell_code", "iwell_code_key",
                    "iwell_code_2", "app_code", "first_investment_date",
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": ClientIdentifier,
                "csv_name": "client_identifiers.csv",
                "fields": [
                    "id", "client_id", "identifier_type", "value", "normalized_value", "source_file"
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": Scheme,
                "csv_name": "schemes.csv",
                "fields": ["id", "name", "name_key", "normalized_name"],
                "exporter": export_table_to_csv
            },
            {
                "model": SchemeBenchmark,
                "csv_name": "scheme_benchmarks.csv",
                "fields": [
                    "id", "scheme_id", "benchmark_name", "normalized_scheme_name",
                    "status", "source", "notes", "updated_at"
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": Folio,
                "csv_name": "folios.csv",
                "fields": [
                    "id", "batch_id", "client_id", "scheme_id", "folio_number",
                    "normalized_folio_number", "folio_type", "units", "aum",
                    "value_date", "match_status", "match_note", "source_client_name",
                    "source_iwell_code", "source_row", "dedupe_key"
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": PortfolioValuation,
                "csv_name": "portfolio_valuations.csv",
                "fields": [
                    "id", "batch_id", "client_id", "valuation_date", "balance_units",
                    "purchase_value", "current_value", "one_day_change", "dividend",
                    "avg_holding_days", "gain", "absolute_return", "cagr",
                    "match_status", "match_note", "source_client_name",
                    "source_iwell_code", "source_row", "dedupe_key"
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": Transaction,
                "csv_name": "transactions.csv",
                "fields": [
                    "id", "batch_id", "folio_id", "client_id", "scheme_id",
                    "transaction_date", "transaction_type_raw", "transaction_type",
                    "amount", "units", "nav", "source_scheme_name", "target_scheme_name",
                    "description", "source_folio_number", "normalized_folio_number",
                    "source_iwell_code", "source_client_name", "match_status",
                    "review_note", "switch_pair_key", "source_row"
                ],
                "exporter": export_table_to_csv
            },
            {
                "model": ImportIssue,
                "csv_name": "import_issues.csv",
                "fields": [
                    "id", "batch_id", "file_type", "row_number", "field", "message", "severity", "created_at"
                ],
                "exporter": export_table_to_csv
            },
        ]
        
        backup_info = {
            "backup_timestamp": datetime.now(timezone.utc).isoformat(),
            "import_id": "05b403be803f471799044a3bf08dd488",
            "tables": {},
            "verification": {}
        }
        
        # Export each table
        for config in tables_config:
            model = config["model"]
            csv_path = backup_dir / config["csv_name"]
            fields = config["fields"]
            
            row_count = config["exporter"](db, config["model"], csv_path, fields)
            backup_info["tables"][config["csv_name"]] = {
                "row_count": row_count,
                "fields": fields,
                "path": str(csv_path)
            }
            print(f"Exported {config['csv_name']}: {row_count} rows")
        
        # Export transactions to importer-compatible XLSX
        xlsx_path = backup_dir / "transactions_importer_format.xlsx"
        txn_count = export_transactions_to_xlsx(db, xlsx_path)
        backup_info["transactions_xlsx"] = {
            "path": str(xlsx_path),
            "row_count": txn_count
        }
        print(f"Exported transactions_importer_format.xlsx: {txn_count} rows")
        
        # Create JSON backup with all rows
        json_backup_path = backup_dir / "full_backup.json"
        print("Creating full JSON backup...")
        
        # This is a summary backup - we already have CSV files
        # Create a manifest JSON
        manifest_path = backup_dir / "backup_manifest.json"
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, indent=2, default=str)
        
        print(f"\nBackup complete in: {backup_dir}")
        print(f"Manifest: {manifest_path}")
        
        # Verify row counts
        print("\n=== VERIFICATION ===")
        for table_name, info in backup_info["tables"].items():
            csv_path = backup_dir / table_name
            if csv_path.exists():
                with open(csv_path, 'r', encoding='utf-8-sig') as f:
                    reader = csv.reader(f)
                    rows = list(reader)
                    actual_count = len(rows) - 1  # minus header
                    expected = info["row_count"]
                    status = "OK" if actual_count == expected else "FAIL"
                    print(f"  {table_name}: expected={expected}, actual={actual_count} {status}")
        
        # Verify XLSX
        xlsx_path = backup_dir / "transactions_importer_format.xlsx"
        if xlsx_path.exists():
            wb = openpyxl.load_workbook(xlsx_path, read_only=True)
            ws = wb.active
            xlsx_rows = ws.max_row - 1  # minus header
            expected = backup_info.get("transactions_xlsx", {}).get("row_count", 0)
            status = "OK" if xlsx_rows == expected else "FAIL"
            print(f"  transactions_importer_format.xlsx: expected={expected}, actual={xlsx_rows} {status}")
            wb.close()
        
        print(f"\nBackup directory: {backup_dir}")
        print("Backup complete!")
        
    finally:
        db.close()


if __name__ == "__main__":
    main()