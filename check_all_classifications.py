import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Client, PortfolioValuation, Transaction, ImportIssue, Scheme
from mfd_dashboard.dashboard import _latest_batch, classify_folio_comparison
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from datetime import date
from decimal import Decimal

db = SessionLocal()
try:
    batch = _latest_batch(db)
    print(f"Batch: {batch.id}")
    
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.batch_id == batch.id)
        .order_by(Transaction.transaction_date, Transaction.id)
    ).all()
    print(f"Total transactions: {len(transactions)}")
    
    folios = db.scalars(
        select(Folio)
        .options(joinedload(Folio.scheme).joinedload(Scheme.benchmark))
    ).all()
    
    mappings = {
        item.scheme_id: item
        for item in db.scalars(select(SchemeBenchmark)).all()
    }
    
    from mfd_dashboard.benchmark_data import load_benchmark_levels
    benchmark_levels = load_benchmark_levels(db)
    
    # Check all folios with Nifty Midcap 150 TRI
    target_folios = []
    for folio in folios:
        if folio.scheme and folio.scheme.benchmark:
            if folio.scheme.benchmark.benchmark_name == "Nifty Midcap 150 TRI":
                target_folios.append(folio)
    
    print(f"Target folios found: {len(target_folios)}")
    
    classification_counts = {}
    for folio in target_folios:
        folio_transactions = [t for t in transactions if t.folio_id == folio.id]
        dated_transactions = [
            DatedAmount(
                flow_date=t.transaction_date,
                amount=t.amount,
                kind=t.transaction_type,
            )
            for t in folio_transactions
        ]
        
        valuation_date = folio.value_date or batch.report_date
        metrics = calculate_folio_metrics(
            dated_transactions,
            current_value=folio.aum,
            valuation_date=valuation_date,
        )
        
        mapping = mappings.get(folio.scheme_id)
        benchmark_name = mapping.benchmark_name if mapping else 'Other / Unmapped'
        benchmark_status = mapping.status if mapping else 'needs_mapping'
        
        classification = classify_folio_comparison(
            dated_transactions=dated_transactions,
            metrics=metrics,
            benchmark_name=benchmark_name,
            benchmark_status=benchmark_status,
            benchmark_levels=benchmark_levels,
            valuation_date=valuation_date,
            folio_aum=folio.aum,
        )
        
        ct = classification['comparison_type']
        classification_counts[ct] = classification_counts.get(ct, 0) + 1
    
    print("\nClassification counts for Nifty Midcap 150 TRI folios:")
    for ct, count in classification_counts.items():
        print(f"  {ct}: {count}")
finally:
    db.close()