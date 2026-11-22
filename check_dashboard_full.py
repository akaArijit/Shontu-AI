import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Client, PortfolioValuation, Transaction, ImportIssue, Scheme
from mfd_dashboard.dashboard import _latest_batch, classify_folio_comparison
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.benchmark_data import load_benchmark_levels
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from datetime import date
from decimal import Decimal
from collections import defaultdict

db = SessionLocal()
try:
    batch = _latest_batch(db)
    print(f"Batch: {batch.id}")
    
    clients = db.scalars(select(Client).order_by(Client.name)).all()
    print(f"Clients: {len(clients)}")
    
    folios = db.scalars(
        select(Folio)
        .options(
            joinedload(Folio.client),
            joinedload(Folio.scheme).joinedload(Scheme.benchmark),
        )
        .order_by(Folio.folio_number, Folio.scheme_id)
    ).all()
    print(f"Folios: {len(folios)}")
    
    valuations = db.scalars(
        select(PortfolioValuation)
        .options(joinedload(PortfolioValuation.client))
        .order_by(PortfolioValuation.source_row)
    ).all()
    print(f"Valuations: {len(valuations)}")
    
    mappings = {
        item.scheme_id: item
        for item in db.scalars(select(SchemeBenchmark)).all()
    }
    print(f"Mappings: {len(mappings)}")
    
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.batch_id == batch.id)
        .order_by(Transaction.transaction_date, Transaction.id)
    ).all()
    print(f"Transactions: {len(transactions)}")
    
    transactions_by_folio = defaultdict(list)
    for transaction in transactions:
        if transaction.folio_id is not None:
            transactions_by_folio[transaction.folio_id].append(transaction)
    
    # NOW call load_benchmark_levels
    print("\n--- Calling load_benchmark_levels ---")
    benchmark_levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels returned {len(benchmark_levels)} keys")
    if benchmark_levels:
        for k in list(benchmark_levels.keys())[:5]:
            print(f"  {k}: {len(benchmark_levels[k])} levels")
    else:
        print("  EMPTY!")
    
    # Now mimic the folio loop
    folios_by_client = defaultdict(list)
    for folio in folios:
        if folio.client_id is not None:
            folios_by_client[folio.client_id].append(folio)
    
    real_comparison_count = 0
    levels_missing_count = 0
    
    for folio in folios:
        mapping = mappings.get(folio.scheme_id)
        scheme_name = folio.scheme.name if folio.scheme else "Not available"
        benchmark_name = (
            mapping.benchmark_name if mapping is not None else "Other / Unmapped"
        )
        benchmark_status = (
            mapping.status if mapping is not None else "needs_mapping"
        )
        
        folio_transactions = transactions_by_folio.get(folio.id, [])
        dated_transactions = [
            DatedAmount(
                flow_date=item.transaction_date,
                amount=item.amount,
                kind=item.transaction_type,
            )
            for item in folio_transactions
        ]
        valuation_date = folio.value_date or batch.report_date
        metrics = calculate_folio_metrics(
            dated_transactions,
            current_value=folio.aum,
            valuation_date=valuation_date,
        )
        
        classification = classify_folio_comparison(
            dated_transactions=dated_transactions,
            metrics=metrics,
            benchmark_name=benchmark_name,
            benchmark_status=benchmark_status,
            benchmark_levels=benchmark_levels,
            valuation_date=valuation_date,
            folio_aum=folio.aum,
        )
        
        comparison_type = classification["comparison_type"]
        
        if comparison_type == "real_comparison":
            real_comparison_count += 1
            norm_bm = normalize_header(benchmark_name)
            levels = benchmark_levels.get(norm_bm, {})
            if not levels:
                levels_missing_count += 1
                print(f"  MISSING KEY for folio {folio.folio_number}: benchmark={benchmark_name}, norm={norm_bm}")
    
    print(f"\nReal comparison folios: {real_comparison_count}")
    print(f"Levels missing in real_comparison: {levels_missing_count}")
    
finally:
    db.close()