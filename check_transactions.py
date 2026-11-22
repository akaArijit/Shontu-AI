import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Scheme, Transaction
from sqlalchemy import select
from sqlalchemy.orm import joinedload

db = SessionLocal()
try:
    folios = db.scalars(
        select(Folio)
        .options(
            joinedload(Folio.scheme).joinedload(Scheme.benchmark)
        )
    ).all()
    
    target_folios = []
    for folio in folios:
        if folio.scheme and folio.scheme.benchmark:
            if folio.scheme.benchmark.benchmark_name == 'Nifty Midcap 150 TRI':
                target_folios.append(folio)
    
    print(f'Target folios found: {len(target_folios)}')
    
    # Get transactions for each folio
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
    
    for folio in target_folios:
        folio_transactions = transactions_by_folio.get(folio.id, [])
        print(f'Folio: {folio.folio_number}, Transactions: {len(folio_transactions)}')
        if folio_transactions:
            for t in folio_transactions[:3]:
                print(f'  {t.transaction_date} {t.transaction_type} {t.amount}')
        print()
finally:
    db.close()