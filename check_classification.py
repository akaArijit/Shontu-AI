import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Client, PortfolioValuation, Transaction, ImportIssue, Scheme
from mfd_dashboard.dashboard import _latest_batch, classify_folio_comparison
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from datetime import date
from decimal import Decimal

db = SessionLocal()
try:
    batch = _latest_batch(db)
    print(f"Batch: {batch.id}")
    
    # Get transactions
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.batch_id == batch.id)
        .order_by(Transaction.transaction_date, Transaction.id)
    ).all()
    print(f"Transactions: {len(transactions)}")
    
    # Get folios with Nifty Midcap 150 TRI
    folios = db.scalars(
        select(Folio)
        .options(joinedload(Folio.scheme).joinedload(Scheme.benchmark))
    ).all()
    
    target_folios = []
    for folio in folios:
        if folio.scheme and folio.scheme.benchmark:
            if folio.scheme.benchmark.benchmark_name == "Nifty Midcap 150 TRI":
                target_folios.append(folio)
    
    print(f"Target folios found: {len(target_folios)}")
    
    # Get mappings
    mappings = {
        item.scheme_id: item
        for item in db.scalars(select(SchemeBenchmark)).all()
    }
    
    # Get benchmark levels
    from mfd_dashboard.benchmark_data import load_benchmark_levels
    benchmark_levels = load_benchmark_levels(db)
    
    # Check first target folio
    if target_folios:
        folio = target_folios[0]
        print(f"\nFolio: {folio.folio_number}")
        print(f"  Scheme: {folio.scheme.name if folio.scheme else 'None'}")
        print(f"  Benchmark: {folio.scheme.benchmark.benchmark_name if folio.scheme and folio.scheme.benchmark else 'None'}")
        print(f"  AUM: {folio.aum}")
        
        # Get transactions for this folio
        folio_transactions = [t for t in transactions if t.folio_id == folio.id]
        print(f"  Transactions: {len(folio_transactions)}")
        
        dated_transactions = [
            DatedAmount(
                flow_date=t.transaction_date,
                amount=t.amount,
                kind=t.transaction_type,
            )
            for t in folio_transactions
        ]
        print(f"  Dated transactions: {len(dated_transactions)}")
        
        valuation_date = folio.value_date or batch.report_date
        print(f"  Valuation date: {valuation_date}")
        
        metrics = calculate_folio_metrics(
            dated_transactions,
            current_value=folio.aum,
            valuation_date=valuation_date,
        )
        print(f"  Metrics: xirr={metrics.get('xirr')}, absolute_return={metrics.get('absolute_return')}, first_investment_date={metrics.get('first_investment_date')}, holding_period={metrics.get('holding_period')}, gross_invested={metrics.get('gross_invested')}")
        
        # Classify
        mapping = mappings.get(folio.scheme_id)
        benchmark_name = mapping.benchmark_name if mapping else 'Other / Unmapped'
        benchmark_status = mapping.status if mapping else 'needs_mapping'
        
        print(f"  Benchmark name: {benchmark_name}")
        print(f"  Benchmark status: {benchmark_status}")
        
        classification = classify_folio_comparison(
            dated_transactions=dated_transactions,
            metrics=metrics,
            benchmark_name=benchmark_name,
            benchmark_status=benchmark_status,
            benchmark_levels=benchmark_levels,
            valuation_date=valuation_date,
            folio_aum=folio.aum,
        )
        print(f"  Classification: {classification}")
        
        # Check key lookup
        norm_bm = normalize_header(benchmark_name)
        levels = benchmark_levels.get(norm_bm, {})
        print(f"\nKey lookup:")
        print(f"  benchmark_name: {benchmark_name}")
        print(f"  normalized: {norm_bm}")
        print(f"  key in benchmark_levels: {norm_bm in benchmark_levels}")
        print(f"  levels found: {len(levels) if levels else 0}")
finally:
    db.close()