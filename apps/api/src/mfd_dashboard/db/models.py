"""Database models for the InvestWell snapshot import.

The Client Details, Folios and Portfolio Valuation exports are full snapshots.
The Transaction Statement is a dated ledger used for folio return calculations.
The schema therefore stores:

* the client master (matched by IWELL code where possible),
* folio holdings from the Folios export,
* one client-level valuation from the Portfolio Valuation export,
* dated transactions and paired switch legs,
* scheme-to-benchmark mappings with local review state,
* locally imported benchmark closing levels, and
* import issues / reconciliation warnings.

PAN and similar sensitive identifiers are intentionally absent.  Money and
units use ``Numeric`` so values read from the workbook are not distorted by
floating-point rounding.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    Date,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from mfd_dashboard.db.base import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class UploadBatch(Base):
    """One confirmed set of the InvestWell files."""

    __tablename__ = "upload_batches"
    __table_args__ = (
        # Unique constraint on import_id to prevent duplicate imports
        # Only one row with the same import_id can exist
        UniqueConstraint("import_id", name="uq_import_id"),
        # Unique constraint on idempotency key hash to prevent replay with different files
        UniqueConstraint("idempotency_key_hash", name="uq_idempotency_key_hash"),
        # Partial index: only one active confirmed snapshot per report_date
        # (Implemented as a unique partial index via SQL in init_db)
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    import_id: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    client_file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    folios_file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    portfolio_file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    client_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    folios_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    portfolio_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    report_date: Mapped[date] = mapped_column(Date, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    confirmed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="preview"
    )

    # Import lifecycle status: preview, confirmed, failed, expired, cancelled, archived
    import_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="preview"
    )

    # Confirmation audit fields
    confirmed_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    confirmation_attempt_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_confirmation_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Idempotency fields (DI-H-005)
    idempotency_key_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    transaction_file_name: Mapped[str | None] = mapped_column(String(255))
    transaction_hash: Mapped[str | None] = mapped_column(String(64))
    client_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    clients_imported: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    folio_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    folios_imported: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    portfolio_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    portfolio_imported: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    transaction_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    transactions_imported: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    transaction_skipped: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    transactions_unmatched: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    switch_reviews: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    needs_review: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unmatched_folios: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unmatched_portfolio_rows: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    reconciliation_warnings: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    total_folio_aum: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    total_client_current_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    portfolio_total_current_value: Mapped[Decimal | None] = mapped_column(
        Numeric(20, 2)
    )
    notes: Mapped[str | None] = mapped_column(Text)

    issues: Mapped[list["ImportIssue"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    folios: Mapped[list["Folio"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    valuations: Mapped[list["PortfolioValuation"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    quarantined_transactions: Mapped[list["QuarantinedTransaction"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    duplicate_transaction_groups: Mapped[list["DuplicateTransactionGroup"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    duplicate_transaction_records: Mapped[list["DuplicateTransactionRecord"]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )


class Client(Base):
    __tablename__ = "clients"
    __table_args__ = (
        Index("ix_clients_name_key", "name_key"),
        Index("ix_clients_iwell_code_key", "iwell_code_key"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(220), nullable=False)
    name_key: Mapped[str] = mapped_column(String(240), nullable=False)
    iwell_code: Mapped[str | None] = mapped_column(String(80))
    iwell_code_key: Mapped[str | None] = mapped_column(String(90))
    iwell_code_2: Mapped[str | None] = mapped_column(String(120))
    app_code: Mapped[str | None] = mapped_column(String(100))
    first_investment_date: Mapped[date | None] = mapped_column(Date)
    source_row: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    folios: Mapped[list["Folio"]] = relationship(back_populates="client")
    valuations: Mapped[list["PortfolioValuation"]] = relationship(
        back_populates="client"
    )
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="client")
    identifiers: Mapped[list["ClientIdentifier"]] = relationship(
        back_populates="client", cascade="all, delete-orphan"
    )


class ClientIdentifier(Base):
    """Auditable matching identifiers.  No PAN or contact details are stored."""

    __tablename__ = "client_identifiers"
    __table_args__ = (
        UniqueConstraint(
            "client_id",
            "identifier_type",
            "normalized_value",
            name="uq_client_identifier_value",
        ),
        Index("ix_client_identifier_lookup", "identifier_type", "normalized_value"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE"), nullable=False
    )
    identifier_type: Mapped[str] = mapped_column(String(30), nullable=False)
    value: Mapped[str] = mapped_column(String(180), nullable=False)
    normalized_value: Mapped[str] = mapped_column(String(200), nullable=False)
    source_file: Mapped[str] = mapped_column(String(40), nullable=False, default="clients")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    client: Mapped[Client] = relationship(back_populates="identifiers")


class Scheme(Base):
    __tablename__ = "schemes"
    __table_args__ = (Index("ix_schemes_name_key", "name_key", unique=True),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    name_key: Mapped[str] = mapped_column(String(320), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(320), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    folios: Mapped[list["Folio"]] = relationship(back_populates="scheme")
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="scheme"
    )
    benchmark: Mapped["SchemeBenchmark | None"] = relationship(
        back_populates="scheme", uselist=False
    )


class SchemeBenchmark(Base):
    """Scheme-to-benchmark mapping with local review state.

    Automatic keyword matches start as ``needs_review``.  A mapping saved from
    the local review screen becomes ``reviewed`` and is preserved when a new
    InvestWell snapshot is confirmed.
    """

    __tablename__ = "scheme_benchmarks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    benchmark_name: Mapped[str] = mapped_column(String(180), nullable=False)
    normalized_scheme_name: Mapped[str] = mapped_column(String(320), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="needs_review"
    )
    source: Mapped[str] = mapped_column(String(30), nullable=False, default="auto")
    notes: Mapped[str | None] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    scheme: Mapped[Scheme] = relationship(back_populates="benchmark")


class BenchmarkLevel(Base):
    """One locally imported closing level for a benchmark and date.

    Levels are reference data, not part of an InvestWell snapshot, so a new
    snapshot import does not delete them.  The unique key uses a normalized
    benchmark name so casing and punctuation differences update the same row.
    """

    __tablename__ = "benchmark_levels"
    __table_args__ = (
        UniqueConstraint(
            "benchmark_name_key",
            "level_date",
            name="uq_benchmark_level_date",
        ),
        Index("ix_benchmark_levels_name", "benchmark_name_key"),
        Index("ix_benchmark_levels_date", "level_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    benchmark_name: Mapped[str] = mapped_column(String(180), nullable=False)
    benchmark_name_key: Mapped[str] = mapped_column(String(200), nullable=False)
    level_date: Mapped[date] = mapped_column(Date, nullable=False)
    level: Mapped[Decimal] = mapped_column(Numeric(20, 6), nullable=False)
    source_file: Mapped[str] = mapped_column(String(255), nullable=False)
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class Folio(Base):
    """A folio/scheme holding.  A folio can hold multiple schemes."""

    __tablename__ = "folios"
    __table_args__ = (
        UniqueConstraint("dedupe_key", name="uq_folio_dedupe_key"),
        Index("ix_folios_client", "client_id"),
        Index("ix_folios_scheme", "scheme_id"),
        Index("ix_folios_batch", "batch_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE")
    )
    scheme_id: Mapped[int] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False
    )
    folio_number: Mapped[str] = mapped_column(String(140), nullable=False)
    normalized_folio_number: Mapped[str] = mapped_column(String(160), nullable=False)
    folio_type: Mapped[str | None] = mapped_column(String(80))
    units: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    aum: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    value_date: Mapped[date] = mapped_column(Date, nullable=False)
    match_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="matched"
    )
    match_note: Mapped[str | None] = mapped_column(Text)
    source_client_name: Mapped[str | None] = mapped_column(String(220))
    source_iwell_code: Mapped[str | None] = mapped_column(String(80))
    source_row: Mapped[int | None] = mapped_column(Integer)
    dedupe_key: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    batch: Mapped[UploadBatch] = relationship(back_populates="folios")
    client: Mapped[Client | None] = relationship(back_populates="folios")
    scheme: Mapped[Scheme] = relationship(back_populates="folios")
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="folio"
    )


class PortfolioValuation(Base):
    """One client-level row from the Portfolio Valuation report."""

    __tablename__ = "portfolio_valuations"
    __table_args__ = (
        UniqueConstraint("dedupe_key", name="uq_portfolio_valuation_dedupe_key"),
        Index("ix_portfolio_valuations_client", "client_id"),
        Index("ix_portfolio_valuations_batch", "batch_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE")
    )
    valuation_date: Mapped[date] = mapped_column(Date, nullable=False)
    balance_units: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    purchase_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    current_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    one_day_change: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    dividend: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    avg_holding_days: Mapped[int | None] = mapped_column(Integer)
    gain: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    absolute_return: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    cagr: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    match_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="matched"
    )
    match_note: Mapped[str | None] = mapped_column(Text)
    source_client_name: Mapped[str | None] = mapped_column(String(220))
    source_iwell_code: Mapped[str | None] = mapped_column(String(80))
    source_row: Mapped[int | None] = mapped_column(Integer)
    dedupe_key: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    batch: Mapped[UploadBatch] = relationship(back_populates="valuations")
    client: Mapped[Client | None] = relationship(back_populates="valuations")


class Transaction(Base):
    """One normalized transaction from the InvestWell transaction statement.

    PAN and other sensitive columns are never mapped or stored.  A transaction
    can be retained even when its folio or scheme cannot be matched; in that case
    it is excluded from calculations and shown as an import issue.
    """

    __tablename__ = "transactions"
    __table_args__ = (
        Index("ix_transactions_batch", "batch_id"),
        Index("ix_transactions_folio", "folio_id"),
        Index("ix_transactions_client", "client_id"),
        Index("ix_transactions_date", "transaction_date"),
        Index("ix_transactions_import_id", "import_id"),
        Index("ix_transactions_identity_key", "transaction_identity_key"),
        Index("ix_transactions_duplicate_group", "duplicate_group_id"),
        Index("ix_transactions_quarantine", "quarantine_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    folio_id: Mapped[int | None] = mapped_column(
        ForeignKey("folios.id", ondelete="CASCADE")
    )
    client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE")
    )
    scheme_id: Mapped[int | None] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE")
    )
    transaction_date: Mapped[date | None] = mapped_column(Date)
    transaction_type_raw: Mapped[str] = mapped_column(String(160), nullable=False)
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    units: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    nav: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    source_scheme_name: Mapped[str | None] = mapped_column(String(300))
    target_scheme_name: Mapped[str | None] = mapped_column(String(300))
    description: Mapped[str | None] = mapped_column(Text)
    source_folio_number: Mapped[str] = mapped_column(String(140), nullable=False)
    normalized_folio_number: Mapped[str] = mapped_column(String(160), nullable=False)
    source_iwell_code: Mapped[str | None] = mapped_column(String(80))
    source_client_name: Mapped[str | None] = mapped_column(String(220))
    match_status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="matched"
    )
    review_note: Mapped[str | None] = mapped_column(Text)
    switch_pair_key: Mapped[str | None] = mapped_column(String(80))
    source_row: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # ==================== TRACEABILITY FIELDS (DI-H-004) ====================
    # Source file metadata
    source_file: Mapped[str | None] = mapped_column(String(40), nullable=True)  # "clients", "folios", "portfolio", "transactions"
    source_sheet_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    import_id: Mapped[str | None] = mapped_column(String(80), nullable=True)  # Denormalized from UploadBatch
    uploaded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    file_checksum: Mapped[str | None] = mapped_column(String(64), nullable=True)  # SHA256 of source file
    
    # Row-level traceability
    original_row_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)  # SHA256 of original row data
    transaction_identity_key: Mapped[str | None] = mapped_column(String(500), nullable=True)  # Normalized identity for duplicate detection
    
    # Duplicate tracking
    duplicate_group_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    duplicate_ordinal: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duplicate_status: Mapped[str | None] = mapped_column(String(30), nullable=True)  # detected, quarantined, resolved, released, archived
    
    # Orphan/quarantine tracking
    orphan_reason: Mapped[str | None] = mapped_column(String(50), nullable=True)  # OrphanTransactionReason value
    orphan_status: Mapped[str | None] = mapped_column(String(30), nullable=True)  # OrphanTransactionStatus value
    validation_errors: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON array of validation issues
    quarantine_status: Mapped[str | None] = mapped_column(String(30), nullable=True)  # detected, quarantined, resolved, released, archived
    
    # Resolution tracking
    resolution_action: Mapped[str | None] = mapped_column(String(40), nullable=True)  # keep_first, release_all, archive, etc.
    resolved_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolution_timestamp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # ==========================================================================

    batch: Mapped[UploadBatch] = relationship(back_populates="transactions")
    folio: Mapped[Folio | None] = relationship(back_populates="transactions")
    client: Mapped[Client | None] = relationship(back_populates="transactions")
    scheme: Mapped[Scheme | None] = relationship(back_populates="transactions")
    resolved_by: Mapped[User | None] = relationship()

    def to_traceability_dict(self, mask_sensitive: bool = True) -> dict:
        """Return traceability dictionary for API responses."""
        from mfd_dashboard.masking import get_pseudonym_map
        
        pseudonym_map = get_pseudonym_map() if mask_sensitive else None
        
        def mask(value: str | None, field_type: str) -> str | None:
            if not mask_sensitive or value is None:
                return value
            if field_type in ("client_name", "name", "source_client_name"):
                return pseudonym_map.get_client_name(value)
            elif field_type in ("folio_number", "folio_no", "source_folio_number", "normalized_folio_number"):
                return pseudonym_map.get_folio_number(value)
            elif field_type in ("iwell_code", "iwell_code_2", "app_code", "source_iwell_code"):
                return pseudonym_map.get_client_code(value)
            return value
        
        return {
            # Core identification
            "id": self.id,
            "batch_id": self.batch_id,
            "import_id": self.import_id,
            
            # Source file traceability
            "source_file": self.source_file,
            "source_sheet_name": self.source_sheet_name,
            "source_row": self.source_row,
            "source_sheet_name": self.source_sheet_name,
            "original_row_hash": self.original_row_hash,
            "file_checksum": self.file_checksum,
            
            # Batch timestamps
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
            "confirmed_at": self.confirmed_at.isoformat() if self.confirmed_at else None,
            
            # Transaction identity
            "transaction_identity_key": self.transaction_identity_key,
            "folio_number": mask(self.normalized_folio_number, "folio_number"),
            "scheme_name": self.source_folio_number,  # Note: this is the scheme name from source
            "transaction_type": self.transaction_type,
            "transaction_type_raw": self.transaction_type_raw,
            "transaction_date": self.transaction_date.isoformat() if self.transaction_date else None,
            "amount": float(self.amount) if self.amount else None,
            "units": float(self.units) if self.units else None,
            "nav": float(self.nav) if self.nav else None,
            
            # Source references (masked)
            "source_folio_number": mask(self.source_folio_number, "folio_number"),
            "normalized_folio_number": mask(self.normalized_folio_number, "folio_number"),
            "source_iwell_code": mask(self.source_iwell_code, "iwell_code"),
            "source_client_name": mask(self.source_client_name, "client_name"),
            "source_scheme_name": self.source_scheme_name,
            "target_scheme_name": self.target_scheme_name,
            "description": self.description,
            
            # Matching status
            "match_status": self.match_status,
            "review_note": self.review_note,
            
            # Duplicate tracking
            "duplicate_group_id": self.duplicate_group_id,
            "duplicate_ordinal": self.duplicate_ordinal,
            "duplicate_status": self.duplicate_status,
            
            # Orphan/quarantine tracking
            "orphan_reason": self.orphan_reason,
            "orphan_status": self.orphan_status,
            "validation_errors": self.validation_errors,
            "quarantine_status": self.quarantine_status,
            
            # Resolution tracking
            "resolution_action": self.resolution_action,
            "resolved_by_user_id": self.resolved_by_user_id,
            "resolution_timestamp": self.resolution_timestamp.isoformat() if self.resolution_timestamp else None,
            
            # Relationships (IDs only)
            "folio_id": self.folio_id,
            "client_id": self.client_id,
            "scheme_id": self.scheme_id,
            
            # Audit
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ImportIssue(Base):
    __tablename__ = "import_issues"
    __table_args__ = (Index("ix_import_issues_batch", "batch_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    file_type: Mapped[str] = mapped_column(String(40), nullable=False)
    row_number: Mapped[int | None] = mapped_column(Integer)
    field: Mapped[str | None] = mapped_column(String(100))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="warning")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    batch: Mapped[UploadBatch] = relationship(back_populates="issues")


class User(Base):
    """Application user with role-based access control."""

    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("username", name="uq_user_username"),
        UniqueConstraint("email", name="uq_user_email"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(220))
    role: Mapped[str] = mapped_column(String(30), nullable=False, default="viewer")
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    api_keys: Mapped[list["APIKey"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def has_role(self, required_role: str) -> bool:
        """Check if user has at least the required role."""
        role_hierarchy = {"viewer": 1, "admin": 2}
        return role_hierarchy.get(self.role, 0) >= role_hierarchy.get(required_role, 0)


class APIKey(Base):
    """API key for programmatic access."""

    __tablename__ = "api_keys"
    __table_args__ = (
        UniqueConstraint("key_hash", name="uq_api_key_hash"),
        UniqueConstraint("user_id", "name", name="uq_user_key_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    key_prefix: Mapped[str] = mapped_column(String(12), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False, default="viewer")
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped[User] = relationship(back_populates="api_keys")

    @classmethod
    def generate_key(cls) -> tuple[str, str, str]:
        """Generate a new API key. Returns (raw_key, key_hash, key_prefix)."""
        import secrets
        import hashlib
        raw = f"mfd_{secrets.token_urlsafe(32)}"
        key_hash = hashlib.sha256(raw.encode()).hexdigest()
        key_prefix = raw[:12]
        return raw, key_hash, key_prefix

    @classmethod
    def hash_key(cls, raw_key: str) -> str:
        import hashlib
        return hashlib.sha256(raw_key.encode()).hexdigest()


class ImportStatus(str, Enum):
    """Import lifecycle status."""
    PREVIEW = "preview"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


class TriFetchJobStatus(str, Enum):
    """TRI fetch job status."""
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RECOVERING = "recovering"  # Job being recovered after crash/stale state


class TriFetchJob(Base):
    """Background job for fetching TRI data from NSE."""

    __tablename__ = "tri_fetch_jobs"
    __table_args__ = (
        Index("ix_tri_fetch_jobs_benchmark", "benchmark_name"),
        Index("ix_tri_fetch_jobs_status", "status"),
        Index("ix_tri_fetch_jobs_created", "created_at"),
        Index("ix_tri_fetch_jobs_lock_expires", "lock_expires_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    benchmark_name: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[TriFetchJobStatus] = mapped_column(
        SQLEnum(TriFetchJobStatus),
        nullable=False,
        default=TriFetchJobStatus.QUEUED,
    )
    years: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    max_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=3)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Results
    records_processed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_created: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_updated: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Locking to prevent concurrent jobs for same benchmark
    lock_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    lock_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    lock_owner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)  # Worker/process ID
    lock_acquired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Recovery tracking
    recovery_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_recovery_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Requestor
    requested_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    requested_by: Mapped[User | None] = relationship()

    def to_dict(self, mask_sensitive: bool = True) -> dict:
        """Convert to dictionary for API response."""
        duration = None
        if self.started_at and self.completed_at:
            duration = (self.completed_at - self.started_at).total_seconds()
        
        # Mask lock token in all responses
        lock_token = self.lock_token
        if mask_sensitive and lock_token:
            lock_token = lock_token[:8] + "..." + lock_token[-4:] if len(lock_token) > 12 else "[MASKED]"
        
        return {
            "job_id": self.id,
            "benchmark_name": self.benchmark_name,
            "status": self.status.value,
            "years": self.years,
            "attempt": self.attempt,
            "max_attempts": self.max_attempts,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration_seconds": duration,
            "records_processed": self.records_processed,
            "records_created": self.records_created,
            "records_updated": self.records_updated,
            "error_message": self.error_message if not mask_sensitive else self._mask_error(self.error_message),
            "lock_token": lock_token,
            "lock_expires_at": self.lock_expires_at.isoformat() if self.lock_expires_at else None,
            "lock_owner_id": self.lock_owner_id,
            "lock_acquired_at": self.lock_acquired_at.isoformat() if self.lock_acquired_at else None,
            "last_heartbeat_at": self.last_heartbeat_at.isoformat() if self.last_heartbeat_at else None,
            "recovery_count": self.recovery_count,
            "last_recovery_at": self.last_recovery_at.isoformat() if self.last_recovery_at else None,
            "requested_by": self.requested_by.username if self.requested_by else None,
        }

    @staticmethod
    def _mask_error(msg: str | None) -> str | None:
        """Mask sensitive data in error messages."""
        if not msg:
            return None
        # Mask potential sensitive patterns
        import re
        msg = re.sub(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[CARD]', msg)  # Credit card
        msg = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', msg)  # Email
        # API keys with = or space separator
        msg = re.sub(r'(?i)(api[\s_-]?key|token|secret|password)\s*=\s*[^&\s]+', r'\1=[MASKED]', msg)
        msg = re.sub(r'(?i)(api[\s_-]?key|token|secret|password)\s+[^&\s]+', r'\1 [MASKED]', msg)
        return msg


class ImportArchiveStatus(str, Enum):
    """Import archive status."""
    ACTIVE = "active"           # Archive created, available for review
    ARCHIVED = "archived"       # Superseded by newer import


class ImportArchive(Base):
    """
    Historical audit archive of a confirmed import snapshot.
    
    Created immediately before a new import replaces the current snapshot.
    Preserves all portfolio state, benchmark calculations, and audit data
    from the previous import for regulatory/compliance purposes.
    """

    __tablename__ = "import_archives"
    __table_args__ = (
        Index("ix_import_archives_batch", "original_batch_id"),
        Index("ix_import_archives_status", "status"),
        Index("ix_import_archives_created", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    original_batch_id: Mapped[int] = mapped_column(Integer, nullable=False)
    import_id: Mapped[str] = mapped_column(String(80), nullable=False)
    report_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[ImportArchiveStatus] = mapped_column(
        SQLEnum(ImportArchiveStatus),
        nullable=False,
        default=ImportArchiveStatus.ACTIVE,
    )
    
    # Archive metadata
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    archived_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    superseded_by_batch_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Snapshot counts
    client_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    folio_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    portfolio_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    transaction_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    scheme_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    issue_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    # Checksums for integrity verification
    client_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    folios_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    portfolio_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    transaction_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    
    # Aggregated financial data (masked in API responses)
    total_folio_aum: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    total_client_current_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    portfolio_total_current_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 2))
    
    # Benchmark graph snapshot (JSON)
    benchmark_graph_snapshot: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Data quality summary
    data_quality_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Notes
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Relationships
    archived_by: Mapped[User | None] = relationship()

    def to_dict(self, mask_sensitive: bool = True, include_details: bool = False) -> dict:
        """Convert to dictionary for API response."""
        base = {
            "archive_id": self.id,
            "original_batch_id": self.original_batch_id,
            "import_id": self.import_id,
            "report_date": self.report_date.isoformat() if self.report_date else None,
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "archived_by": self.archived_by.username if self.archived_by else None,
            "superseded_by_batch_id": self.superseded_by_batch_id,
            "snapshot_counts": {
                "clients": self.client_count,
                "folios": self.folio_count,
                "portfolio_rows": self.portfolio_count,
                "transactions": self.transaction_count,
                "schemes": self.scheme_count,
                "issues": self.issue_count,
            },
            "checksums": {
                "client_hash": self.client_hash,
                "folios_hash": self.folios_hash,
                "portfolio_hash": self.portfolio_hash,
                "transaction_hash": self.transaction_hash,
            },
            "financial_summary": {
                "total_folio_aum": float(self.total_folio_aum) if self.total_folio_aum else None,
                "total_client_current_value": float(self.total_client_current_value) if self.total_client_current_value else None,
                "portfolio_total_current_value": float(self.portfolio_total_current_value) if self.portfolio_total_current_value else None,
            },
            "has_benchmark_graph": self.benchmark_graph_snapshot is not None,
            "has_data_quality_summary": self.data_quality_summary is not None,
            "notes": self.notes,
        }
        
        if include_details:
            base["benchmark_graph_snapshot"] = self.benchmark_graph_snapshot
            base["data_quality_summary"] = self.data_quality_summary
        
        return base


class OrphanTransactionStatus(str, Enum):
    """Status of an orphan transaction in the quarantine workflow."""
    DETECTED = "detected"           # Orphan transaction detected during preview
    QUARANTINED = "quarantined"     # Transaction moved to quarantine
    RESOLVED = "resolved"           # Orphan resolved (matched after correction)
    RELEASED = "released"           # Released from quarantine (business decision)
    ARCHIVED = "archived"           # Archived with import snapshot


class OrphanTransactionReason(str, Enum):
    """Reason codes for orphan transactions."""
    MISSING_FOLIO = "missing_folio"
    FOLIO_NOT_FOUND = "folio_not_found"
    SCHEME_MISMATCH = "scheme_mismatch"
    MISSING_SCHEME = "missing_scheme"
    MISSING_CLIENT = "missing_client"
    CLIENT_MISMATCH = "client_mismatch"
    AMBIGUOUS_MATCH = "ambiguous_match"
    FOLIO_REMOVED = "folio_removed"
    PRIOR_IMPORT_FOLIO = "prior_import_folio"
    DUPLICATE_TRANSACTION_KEY = "duplicate_transaction_key"
    MISSING_TRANSACTION_DATE = "missing_transaction_date"
    MISSING_TRANSACTION_AMOUNT = "missing_transaction_amount"
    INVALID_TRANSACTION_TYPE = "invalid_transaction_type"
    INVALID_SCHEME_REFERENCE = "invalid_scheme_reference"
    MISSING_FOLIO_NUMBER = "missing_folio_number"
    CLIENT_NOT_MATCHED = "client_not_matched"
    FOLIO_CLIENT_MISMATCH = "folio_client_mismatch"
    TRANSACTION_CLIENT_MISMATCH = "transaction_client_mismatch"
    DUPLICATE_TRANSACTION = "duplicate_transaction"
    INVALID_SCHEME_NAME = "invalid_scheme_name"
    FOLIO_SCHEME_MISMATCH = "folio_scheme_mismatch"


class DuplicateTransactionStatus(str, Enum):
    """Status of a duplicate transaction in the quarantine workflow."""
    DETECTED = "detected"           # Duplicate transaction detected during preview
    QUARANTINED = "quarantined"     # Transaction moved to quarantine
    RESOLVED = "resolved"           # Duplicate resolved (kept first, others quarantined)
    RELEASED = "released"           # Released from quarantine (business decision)
    ARCHIVED = "archived"           # Archived with import snapshot


class DuplicateTransactionReason(str, Enum):
    """Reason codes for duplicate transactions."""
    DUPLICATE_WITHIN_IMPORT = "duplicate_within_import"
    DUPLICATE_ACROSS_FILES = "duplicate_across_files"
    DUPLICATE_AGAINST_EXISTING_SNAPSHOT = "duplicate_against_existing_snapshot"
    DUPLICATE_WITH_DIFFERENT_FORMATTING = "duplicate_with_different_formatting"
    DUPLICATE_ACROSS_IMPORT_BATCHES = "duplicate_across_import_batches"


class DuplicateTransactionGroup(Base):
    """
    Group of duplicate transactions sharing the same identity key.
    
    Each group represents a set of transactions that are considered
    duplicates of each other based on their normalized identity key.
    """
    
    __tablename__ = "duplicate_transaction_groups"
    __table_args__ = (
        Index("ix_duplicate_groups_batch", "batch_id"),
        Index("ix_duplicate_groups_identity", "identity_key"),
        Index("ix_duplicate_groups_status", "status"),
        Index("ix_duplicate_groups_created", "created_at"),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    
    # Group identification
    group_id: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    identity_key: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # Group metadata
    size: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    representative_row: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Resolution tracking (DI-H-004)
    resolution_action: Mapped[str | None] = mapped_column(String(40), nullable=True)  # keep_first, release_all, archive
    retained_source_row: Mapped[int | None] = mapped_column(Integer, nullable=True)  # source_row of retained transaction
    
    # Status
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="detected"
    )
    
    # Audit trail
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Relationships
    batch: Mapped[UploadBatch] = relationship(back_populates="duplicate_transaction_groups")
    resolved_by: Mapped[User | None] = relationship()
    records: Mapped[list["DuplicateTransactionRecord"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )


class DuplicateTransactionRecord(Base):
    """
    Individual duplicate transaction record within a group.
    
    Each record represents one occurrence of a duplicate transaction.
    The first ordinal (1) is typically kept; others are quarantined.
    """
    
    __tablename__ = "duplicate_transaction_records"
    __table_args__ = (
        Index("ix_duplicate_records_batch", "batch_id"),
        Index("ix_duplicate_records_group", "group_id"),
        Index("ix_duplicate_records_status", "status"),
        Index("ix_duplicate_records_reason", "reason"),
        Index("ix_duplicate_records_folio", "source_folio_number"),
        Index("ix_duplicate_records_created", "created_at"),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    group_id: Mapped[str] = mapped_column(
        String(80), ForeignKey("duplicate_transaction_groups.group_id"), nullable=False
    )
    
    # Transaction identification
    source_row: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_folio_number: Mapped[str | None] = mapped_column(String(140), nullable=True)
    normalized_folio_number: Mapped[str | None] = mapped_column(String(160), nullable=True)
    scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    transaction_type_raw: Mapped[str | None] = mapped_column(String(160), nullable=True)
    transaction_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    
    # Transaction data
    transaction_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    units: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    nav: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    source_scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    target_scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Source references
    source_iwell_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    source_client_name: Mapped[str | None] = mapped_column(String(220), nullable=True)
    source_file: Mapped[str | None] = mapped_column(String(40), nullable=True)
    
    # Identity key
    identity_key: Mapped[str] = mapped_column(String(500), nullable=False)
    
    # Group position
    ordinal_in_group: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    group_size: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    
    # Duplicate classification
    reason: Mapped[DuplicateTransactionReason] = mapped_column(
        SQLEnum(DuplicateTransactionReason),
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="detected"
    )
    
    # Audit trail
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Relationships
    batch: Mapped[UploadBatch] = relationship(back_populates="duplicate_transaction_records")
    group: Mapped[DuplicateTransactionGroup] = relationship(back_populates="records")
    resolved_by: Mapped[User | None] = relationship()
    
    def to_dict(self, mask_sensitive: bool = True) -> dict:
        """Convert to dictionary for API response."""
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "group_id": self.group_id,
            "source_row": self.source_row,
            "source_folio_number": self.source_folio_number,
            "normalized_folio_number": self.normalized_folio_number,
            "scheme_name": self.scheme_name,
            "transaction_type": self.transaction_type,
            "transaction_date": self.transaction_date.isoformat() if self.transaction_date else None,
            "amount": float(self.amount) if self.amount else None,
            "units": float(self.units) if self.units else None,
            "nav": float(self.nav) if self.nav else None,
            "source_scheme_name": self.source_scheme_name,
            "target_scheme_name": self.target_scheme_name,
            "description": self.description,
            "source_iwell_code": self.source_iwell_code,
            "source_client_name": self.source_client_name,
            "source_file": self.source_file,
            "identity_key": self.identity_key,
            "ordinal_in_group": self.ordinal_in_group,
            "group_size": self.group_size,
            "reason": self.reason.value,
            "status": self.status,
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolved_by": self.resolved_by.username if self.resolved_by else None,
            "resolution_note": self.resolution_note,
        }


class DuplicateTransactionReport(Base):
    """
    Summary report of duplicate transactions for an import batch.
    Stored as part of import archive for historical audit trail.
    """
    
    __tablename__ = "duplicate_transaction_reports"
    __table_args__ = (
        Index("ix_duplicate_reports_batch", "batch_id"),
        Index("ix_duplicate_reports_created", "created_at"),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    
    # Summary counts
    total_duplicates: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_groups: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    by_reason: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON: reason -> count
    by_status: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON: status -> count
    
    # Detailed duplicate records (JSON array)
    group_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    batch: Mapped[UploadBatch] = relationship()
    
    def to_dict(self, mask_sensitive: bool = True) -> dict:
        import json
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "total_duplicates": self.total_duplicates,
            "total_groups": self.total_groups,
            "by_reason": json.loads(self.by_reason) if self.by_reason else {},
            "by_status": json.loads(self.by_status) if self.by_status else {},
            "group_details": json.loads(self.group_details) if self.group_details else [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "archived_at": self.archived_at.isoformat() if self.archived_at else None,
        }


class QuarantinedTransaction(Base):
    """
    Quarantined orphan transactions that cannot be linked to a valid folio/client.
    
    These transactions are detected during import preview/confirmation and
    isolated so they don't affect portfolio calculations, XIRR, benchmark
    comparisons, or dashboard totals. They remain accessible for admin
    review and resolution.
    """

    __tablename__ = "quarantined_transactions"
    __table_args__ = (
        Index("ix_quarantined_transactions_batch", "batch_id"),
        Index("ix_quarantined_transactions_status", "status"),
        Index("ix_quarantined_transactions_folio", "source_folio_number"),
        Index("ix_quarantined_transactions_client", "matched_client_id"),
        Index("ix_quarantined_transactions_created", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    
    # Transaction identification
    source_row: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_folio_number: Mapped[str | None] = mapped_column(String(140), nullable=True)
    normalized_folio_number: Mapped[str | None] = mapped_column(String(160), nullable=True)
    scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    transaction_type_raw: Mapped[str | None] = mapped_column(String(160), nullable=True)
    transaction_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    
    # Transaction data
    transaction_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    units: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    nav: Mapped[Decimal | None] = mapped_column(Numeric(20, 4), nullable=True)
    source_scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    target_scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Client/Folio references (what we could determine)
    source_folio_number: Mapped[str | None] = mapped_column(String(140), nullable=True)
    normalized_folio_number: Mapped[str | None] = mapped_column(String(160), nullable=True)
    source_iwell_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    source_client_name: Mapped[str | None] = mapped_column(String(220), nullable=True)
    matched_client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id", ondelete="SET NULL"), nullable=True
    )
    matched_folio_id: Mapped[int | None] = mapped_column(
        ForeignKey("folios.id", ondelete="SET NULL"), nullable=True
    )
    
    # Orphan classification
    reason: Mapped[OrphanTransactionReason] = mapped_column(
        SQLEnum(OrphanTransactionReason),
        nullable=False
    )
    status: Mapped[OrphanTransactionStatus] = mapped_column(
        SQLEnum(OrphanTransactionStatus),
        nullable=False,
        default=OrphanTransactionStatus.DETECTED
    )
    
    # Detailed reason and context
    reason_detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_row: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transaction_type_raw: Mapped[str | None] = mapped_column(String(160), nullable=True)
    source_scheme_name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    source_iwell_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    source_client_name: Mapped[str | None] = mapped_column(String(220), nullable=True)
    
    # Audit trail
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Relationships
    batch: Mapped[UploadBatch] = relationship(back_populates="quarantined_transactions")
    matched_client: Mapped[Client | None] = relationship()
    matched_folio: Mapped[Folio | None] = relationship()
    resolved_by: Mapped[User | None] = relationship()

    def to_dict(self, mask_sensitive: bool = True) -> dict:
        """Convert to dictionary for API response."""
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "source_row": self.source_row,
            "source_folio_number": self.source_folio_number,
            "normalized_folio_number": self.normalized_folio_number,
            "scheme_name": self.scheme_name,
            "transaction_type": self.transaction_type,
            "transaction_date": self.transaction_date.isoformat() if self.transaction_date else None,
            "amount": float(self.amount) if self.amount else None,
            "units": float(self.units) if self.units else None,
            "nav": float(self.nav) if self.nav else None,
            "source_scheme_name": self.source_scheme_name,
            "target_scheme_name": self.target_scheme_name,
            "description": self.description,
            "source_folio_number": self.source_folio_number,
            "normalized_folio_number": self.normalized_folio_number,
            "source_iwell_code": self.source_iwell_code,
            "source_client_name": self.source_client_name,
            "matched_client_id": self.matched_client_id,
            "matched_folio_id": self.matched_folio_id,
            "reason": self.reason.value,
            "status": self.status.value,
            "reason_detail": self.reason_detail,
            "source_row": self.source_row,
            "source_scheme_name": self.source_scheme_name,
            "source_iwell_code": self.source_iwell_code,
            "source_client_name": self.source_client_name,
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolved_by": self.resolved_by.username if self.resolved_by else None,
            "resolution_note": self.resolution_note,
        }


class OrphanTransactionReport(Base):
    """
    Summary report of orphan transactions for an import batch.
    Stored as part of import archive for historical audit trail.
    """

    __tablename__ = "orphan_transaction_reports"
    __table_args__ = (
        Index("ix_orphan_reports_batch", "batch_id"),
        Index("ix_orphan_reports_created", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_id: Mapped[int] = mapped_column(
        ForeignKey("upload_batches.id", ondelete="CASCADE"), nullable=False
    )
    
    # Summary counts
    total_orphans: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    by_reason: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON: reason -> count
    by_status: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON: status -> count
    
    # Detailed orphan records (JSON array)
    orphan_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    batch: Mapped[UploadBatch] = relationship()

    def to_dict(self, mask_sensitive: bool = True) -> dict:
        import json
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "total_orphans": self.total_orphans,
            "by_reason": json.loads(self.by_reason) if self.by_reason else {},
            "by_status": json.loads(self.by_status) if self.by_status else {},
            "orphan_details": json.loads(self.orphan_details) if self.orphan_details else [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "archived_at": self.archived_at.isoformat() if self.archived_at else None,
        }