import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.dashboard import classify_folio_comparison, _check_history_coverage
from mfd_dashboard.db.models import Folio, Transaction, Scheme, SchemeBenchmark
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import select

db = SessionLocal()
try:
    folio_num = "'1000145221"
    folio = db.scalars(select(Folio).where(Folio.folio_number == folio_num)).first()
    print('Folio AUM:', folio.aum)
    print('Folio units:', folio.units)
    print('Folio value_date:', folio.value_date)
    
    # Get benchmark mapping
    mapping = db.scalars(select(SchemeBenchmark).where(SchemeBenchmark.scheme_id == folio.scheme_id)).first()
    benchmark_name = mapping.benchmark_name if mapping else "Other / Unmapped"
    benchmark_status = mapping.status if mapping else "needs_mapping"
    print('Benchmark name:', benchmark_name)
    print('Benchmark status:', benchmark_status)
    
    # Get transactions
    transactions = db.scalars(select(Transaction).where(Transaction.folio_id == folio.id)).all()
    print('Number of transactions:', len(transactions))
    
    # Build dated_transactions
    dated_transactions = [
        DatedAmount(
            flow_date=t.transaction_date,
            amount=t.amount,
            kind=t.transaction_type,
            units=t.units
        )
        for t in transactions
    ]
    
    # Calculate metrics
    metrics = calculate_folio_metrics(
        dated_transactions,
        current_value=folio.aum,
        valuation_date=folio.value_date
    )
    print('Metrics:')
    for k, v in metrics.items():
        print('  ' + k + ': ' + str(v))
    
    # Load benchmark levels
    benchmark_levels = {}
    for item in db.scalars(select(Transaction.__table__.columns)):
        pass
    from mfd_dashboard.db.models import BenchmarkLevel
    for item in db.scalars(select(BenchmarkLevel).order_by(BenchmarkLevel.benchmark_name_key, BenchmarkLevel.level_date)):
        benchmark_levels.setdefault(item.benchmark_name_key, {})[item.level_date] = item.level
    
    print('Benchmark levels for', normalize_header(benchmark_name), ':', list(benchmark_levels.get(normalize_header(benchmark_name), {}).keys()))
    
    # Check coverage
    coverage_ok, coverage_reason = _check_history_coverage(metrics, folio.aum, folio.units)
    print('Coverage ok:', coverage_ok)
    print('Coverage reason:', coverage_reason)
    
    # Classify
    classification = classify_folio_comparison(
        dated_transactions=dated_transactions,
        metrics=metrics,
        benchmark_name=benchmark_name,
        benchmark_status=benchmark_status,
        benchmark_levels=benchmark_levels,
        valuation_date=folio.value_date,
        folio_aum=folio.aum,
        folio_units=folio.units,
        client_first_investment_date=None,
    )
    print('Classification:')
    for k, v in classification.items():
        print('  ' + k + ': ' + str(v))
finally:
    db.close()