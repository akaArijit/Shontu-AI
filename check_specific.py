import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.dashboard import get_dashboard, classify_folio_comparison
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.db.models import Folio, Transaction, Client, Scheme, PortfolioValuation, SchemeBenchmark
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from datetime import date
from decimal import Decimal
from collections import defaultdict

db = SessionLocal()
try:
    # Load benchmark levels
    benchmark_levels = load_benchmark_levels(db)
    print('Benchmark levels keys:', len(benchmark_levels))
    
    # Check for Nifty Midcap 150 TRI
    key = normalize_header('Nifty Midcap 150 TRI')
    print('Nifty Midcap 150 TRI key:', key)
    print('Key in benchmark_levels:', key in benchmark_levels)
    if key in benchmark_levels:
        print('  Levels count:', len(benchmark_levels[key]))
    
    # Get the latest batch
    from mfd_dashboard.dashboard import _latest_batch
    batch = _latest_batch(db)
    print('Latest batch:', batch.id if batch else None)
    
    # Get folios for this batch
    folios = db.scalars(
        select(Folio)
        .options(
            joinedload(Folio.client),
            joinedload(Folio.scheme).joinedload(Scheme.benchmark),
        )
        .order_by(Folio.folio_number, Folio.scheme_id)
    ).all()
    print('Total folios:', len(folios))
    
    # Get transactions for this batch
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.batch_id == batch.id)
        .order_by(Transaction.transaction_date, Transaction.id)
    ).all()
    print('Total transactions:', len(transactions))
    
    # Get mappings
    mappings = {
        item.scheme_id: item
        for item in db.scalars(select(SchemeBenchmark)).all()
    }
    print('Total mappings:', len(mappings))
    
    # Get valuations
    valuations = db.scalars(
        select(PortfolioValuation)
        .options(joinedload(PortfolioValuation.client))
        .order_by(PortfolioValuation.source_row)
    ).all()
    print('Total valuations:', len(valuations))
    
    # Find a specific folio
    target_folio = None
    for folio in folios:
        if folio.folio_number == "'1000145221":
            target_folio = folio
            break
    
    if target_folio:
        print('\nFound folio:', target_folio.folio_number)
        print('  scheme_id:', target_folio.scheme_id)
        print('  scheme_name:', target_folio.scheme.name if target_folio.scheme else None)
        print('  aum:', target_folio.aum)
        
        # Get transactions for this folio
        folio_transactions = [t for t in transactions if t.folio_id == target_folio.id]
        print('  Transactions for this folio:', len(folio_transactions))
        for t in folio_transactions[:5]:
            print('    {} {} {} {}'.format(t.transaction_date, t.transaction_type, t.amount, t.units))
        
        # Check mappings for this scheme
        mapping = mappings.get(target_folio.scheme_id)
        if mapping:
            print('  Mapping: benchmark_name={}, status={}'.format(mapping.benchmark_name, mapping.status))
            benchmark_name = mapping.benchmark_name
            benchmark_status = mapping.status
        else:
            benchmark_name = 'Nifty Midcap 150 TRI'
            benchmark_status = 'reviewed'
        
        # Calculate metrics
        dated_transactions = [
            DatedAmount(
                flow_date=t.transaction_date,
                amount=Decimal(str(t.amount)) if t.amount is not None else None,
                kind=t.transaction_type,
            )
            for t in folio_transactions
            if t.transaction_date is not None and t.amount is not None
        ]
        print('  Dated transactions:', len(dated_transactions))
        
        # Get valuation date
        valuation_date = date(2026, 11, 15)  # From meta
        
        metrics = calculate_folio_metrics(
            dated_transactions,
            current_value=target_folio.aum,
            valuation_date=valuation_date,
        )
        print('  Metrics: xirr={}, absolute_return={}, first_investment_date={}, holding_period={}, gross_invested={}'.format(
            metrics.get('xirr'), metrics.get('absolute_return'), metrics.get('first_investment_date'), metrics.get('holding_period'), metrics.get('gross_invested')
        ))
        
        # Classify
        classification = classify_folio_comparison(
            dated_transactions=dated_transactions,
            metrics=metrics,
            benchmark_name=benchmark_name,
            benchmark_status=benchmark_status,
            benchmark_levels=benchmark_levels,
            valuation_date=valuation_date,
            folio_aum=target_folio.aum,
        )
        print('  Classification:', classification)
        
        # Check levels
        levels = benchmark_levels.get(key, {})
        print('  Levels for key {}: {} entries'.format(key, len(levels)))
        if levels:
            dates = sorted(levels.keys())
            print('  First date:', dates[0], 'Last date:', dates[-1])
finally:
    db.close()