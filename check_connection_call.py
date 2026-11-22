import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import BenchmarkLevel, Client, Folio, PortfolioValuation, SchemeBenchmark, Transaction, ImportIssue, Scheme
from mfd_dashboard.dashboard import _latest_batch
from sqlalchemy import select
from sqlalchemy.orm import joinedload

# Simulate get_dashboard but with db.connection() call first
db = SessionLocal()
try:
    print("=== Simulating get_dashboard with db.connection() call first ===")
    
    # Call db.connection() first like diagnostic endpoint does
    conn = db.connection()
    print(f"Connection ID: {id(conn)}")
    
    # Now do all the queries
    from mfd_dashboard.db.models import Client, Folio, PortfolioValuation, SchemeBenchmark, Transaction, ImportIssue, Scheme
    from mfd_dashboard.dashboard import _latest_batch
    from sqlalchemy import select
    from sqlalchemy.orm import joinedload
    
    batch = _latest_batch(db)
    print(f"Batch: {batch.id if batch else None}")
    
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
    
    # NOW call load_benchmark_levels
    print("\n--- Calling load_benchmark_levels AFTER all above queries + connection() call ---")
    from mfd_dashboard.benchmark_data import load_benchmark_levels
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels result: {len(levels)} keys")
    if levels:
        for k in list(levels.keys())[:5]:
            print(f"  {k}: {len(levels[k])} levels")
    else:
        print("  EMPTY!")
    
finally:
    db.close()