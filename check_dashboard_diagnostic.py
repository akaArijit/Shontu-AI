import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels, benchmark_level_summaries
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import BenchmarkLevel, Client, Folio, PortfolioValuation, SchemeBenchmark, Transaction, ImportIssue, Scheme
from mfd_dashboard.dashboard import _latest_batch
from sqlalchemy import select
from sqlalchemy.orm import joinedload

# Simulate get_dashboard but with diagnostics
db = SessionLocal()
try:
    print("=== Simulating get_dashboard with diagnostics ===")
    
    # Step 1: Get latest batch
    batch = _latest_batch(db)
    print(f"Batch: {batch.id if batch else None}")
    
    # Step 2: Get clients
    clients = db.scalars(select(Client).order_by(Client.name)).all()
    print(f"Clients: {len(clients)}")
    
    # Step 3: Get folios
    folios = db.scalars(
        select(Folio)
        .options(
            joinedload(Folio.client),
            joinedload(Folio.scheme).joinedload(Scheme.benchmark),
        )
        .order_by(Folio.folio_number, Folio.scheme_id)
    ).all()
    print(f"Folios: {len(folios)}")
    
    # Step 4: Get valuations
    valuations = db.scalars(
        select(PortfolioValuation)
        .options(joinedload(PortfolioValuation.client))
        .order_by(PortfolioValuation.source_row)
    ).all()
    print(f"Valuations: {len(valuations)}")
    
    # Step 5: Get mappings
    mappings = {
        item.scheme_id: item
        for item in db.scalars(select(SchemeBenchmark)).all()
    }
    print(f"Mappings: {len(mappings)}")
    
    # Step 6: Get transactions
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.batch_id == batch.id)
        .order_by(Transaction.transaction_date, Transaction.id)
    ).all()
    print(f"Transactions: {len(transactions)}")
    
    # NOW call load_benchmark_levels
    print("\n--- Calling load_benchmark_levels AFTER all above queries ---")
    from mfd_dashboard.benchmark_data import load_benchmark_levels
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels result: {len(levels)} keys")
    if levels:
        for k in list(levels.keys())[:5]:
            print(f"  {k}: {len(levels[k])} levels")
    else:
        print("  EMPTY!")
    
    # Also test raw query now
    from mfd_dashboard.db.models import BenchmarkLevel
    from sqlalchemy import select
    raw_rows = db.scalars(select(BenchmarkLevel).order_by(BenchmarkLevel.benchmark_name_key, BenchmarkLevel.level_date)).all()
    print(f"\nRaw query after all above: {len(raw_rows)} rows")
    
finally:
    db.close()