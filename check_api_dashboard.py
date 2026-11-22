import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.dashboard import get_dashboard
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.db.models import Folio, Transaction, SchemeBenchmark, Scheme
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from datetime import date
from decimal import Decimal

db = SessionLocal()
try:
    # This mimics the get_dashboard logic exactly
    benchmark_levels = load_benchmark_levels(db)
    print('load_benchmark_levels returned {} keys'.format(len(benchmark_levels)))
    
    # Check for Nifty Midcap 150 TRI
    key = normalize_header('Nifty Midcap 150 TRI')
    print('Key for Nifty Midcap 150 TRI:', key)
    print('Key in benchmark_levels:', key in benchmark_levels)
    if key in benchmark_levels:
        print('  Levels count:', len(benchmark_levels[key]))
    
    # Get the folio
    folio = db.scalars(
        select(Folio)
        .options(joinedload(Folio.scheme).joinedload(Scheme.benchmark))
        .where(Folio.folio_number == "'1000145221")
    ).first()
    
    if folio:
        mapping = folio.scheme.benchmark if folio.scheme else None
        benchmark_name = mapping.benchmark_name if mapping else 'Other / Unmapped'
        benchmark_status = mapping.status if mapping else 'needs_mapping'
        
        print('\nFolio:', folio.folio_number)
        print('Benchmark name:', benchmark_name)
        print('Benchmark status:', benchmark_status)
        print('Normalized key:', normalize_header(benchmark_name))
        
        # Get transactions
        from mfd_dashboard.db.models import Transaction
        from mfd_dashboard.dashboard import _latest_batch
        batch = _latest_batch(db)
        transactions = db.scalars(
            select(Transaction)
            .where(Transaction.batch_id == batch.id)
            .where(Transaction.folio_id == folio.id)
        ).all()
        
        dated_transactions = [
            DatedAmount(
                flow_date=t.transaction_date,
                amount=t.amount,
                kind=t.transaction_type,
            )
            for t in transactions
        ]
        print('Dated transactions:', len(dated_transactions))
        
        valuation_date = folio.value_date or batch.report_date
        metrics = calculate_folio_metrics(
            dated_transactions,
            current_value=folio.aum,
            valuation_date=valuation_date,
        )
        print('Metrics:', metrics)
        
        # Now mimic the dashboard logic
        levels = benchmark_levels.get(normalize_header(benchmark_name), {})
        print('\nLevels for this benchmark:', len(levels) if levels else 'EMPTY/MISSING')
        
        if not levels:
            print('-> This would trigger levels_missing')
        else:
            print('-> Levels found, would compute benchmark return')
            
finally:
    db.close()