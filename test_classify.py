import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Scheme, Transaction, BenchmarkLevel
from mfd_dashboard.dashboard import classify_folio_comparison, _latest_batch
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from datetime import date
from decimal import Decimal

db = SessionLocal()
try:
    batch = _latest_batch(db)
    print(f'Batch: {batch.id}')
    
    # Get folios with Nifty Midcap 150 TRI
    folios = db.scalars(
        select(Folio)
        .options(joinedload(Folio.scheme).joinedload(Scheme.benchmark))
    ).all()
    
    target_folios = []
    for folio in folios:
        if folio.scheme and folio.scheme.benchmark:
            if folio.scheme.benchmark.benchmark_name == 'Nifty Midcap 150 TRI':
                target_folios.append(folio)
    
    print(f'Target folios found: {len(target_folios)}')
    
    # Load benchmark levels
    from mfd_dashboard.benchmark_data import load_benchmark_levels
    benchmark_levels = load_benchmark_levels(__import__('mfd_dashboard.db.session', fromlist=['SessionLocal']).SessionLocal())
    
    # Get mappings
    from mfd_dashboard.db.models import SchemeBenchmark
    mappings = {
        item.scheme_id: item
        for item in db.scalars(select(SchemeBenchmark)).all()
    }
    
    # Get transactions
    from mfd_dashboard.dashboard import _latest_batch
    batch = _latest_batch(db)
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.batch_id == batch.id)
        .order_by(Transaction.transaction_date, Transaction.id)
    ).all()
    
    transactions_by_folio = {}
    for transaction in transactions:
        if transaction.folio_id is not None:
            transactions_by_folio[transaction.folio_id] = transactions_by_folio.get(transaction.folio_id, []) + [transaction]
    
    # Test classification for first target folio
    if target_folios:
        folio = target_folios[0]
        print(f'Folio: {folio.folio_number}')
        print(f'  AUM: {folio.aum}')
        print(f'  Scheme: {folio.scheme.name if folio.scheme else None}')
        print(f'  Benchmark: {folio.scheme.benchmark.benchmark_name if folio.scheme and folio.scheme.benchmark else None}')
        
        folio_transactions = [t for t in transactions if t.folio_id == folio.id]
        print(f'  Transactions: {len(folio_transactions)}')
        
        dated_transactions = [
            __import__('mfd_dashboard.calculations', fromlist=['DatedAmount']).DatedAmount(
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
        print(f'  Metrics: xirr={metrics.get("xirr")}, absolute_return={metrics.get("absolute_return")}, first_investment_date={metrics.get("first_investment_date")}, holding_period={metrics.get("holding_period")}, gross_invested={metrics.get("gross_invested")}')
        
        # Test classification
        mapping = __import__('mfd_dashboard.db.models', fromlist=['SchemeBenchmark']).SchemeBenchmark
        mappings = {item.scheme_id: item for item in db.scalars(select(SchemeBenchmark)).all()}
        mapping = mappings.get(folio.scheme_id)
        benchmark_name = mapping.benchmark_name if mapping else 'Other / Unmapped'
        benchmark_status = mapping.status if mapping else 'needs_mapping'
        
        from mfd_dashboard.dashboard import classify_folio_comparison
        from mfd_dashboard.benchmark_data import load_benchmark_levels
        from mfd_dashboard.db.session import SessionLocal
        
        # Load benchmark levels with fresh session
        from mfd_dashboard.db.session import SessionLocal
        levels_session = SessionLocal()
        try:
            benchmark_levels = {}
            for item in levels_session.scalars(
                select(BenchmarkLevel).order_by(
                    BenchmarkLevel.benchmark_name_key,
                    BenchmarkLevel.level_date,
                )
            ):
                benchmark_levels.setdefault(item.benchmark_name_key, {})[item.level_date] = item.level
        finally:
            levels_session.close()
        
        classification = classify_folio_comparison(
            dated_transactions=dated_transactions,
            metrics=metrics,
            benchmark_name=benchmark_name,
            benchmark_status=benchmark_status,
            benchmark_levels=benchmark_levels,
            valuation_date=valuation_date,
            folio_aum=folio.aum,
        )
        print(f'Classification: {classification}')
        
        # Check the folio loop logic
        norm_bm = normalize_header(benchmark_name)
        levels = benchmark_levels.get(norm_bm, {})
        print(f'norm_bm: {norm_bm!r}')
        print(f'levels found: {bool(levels)}')
        if levels:
            print(f'  levels count: {len(levels)}')
        else:
            print('  LEVELS EMPTY!')
            
finally:
    db.close()