from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Transaction, UploadBatch
from sqlalchemy import func

db = SessionLocal()
try:
    # Get latest batch
    batch = db.query(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).first()
    if not batch:
        print("No upload batches found")
    else:
        print(f"Latest batch: {batch.import_id}")
        print(f"  Status: {batch.status}")
        print(f"  Transaction rows: {batch.transaction_rows}")
        print(f"  Transactions imported: {batch.transactions_imported}")
        print(f"  Transactions unmatched: {batch.transactions_unmatched}")
        print(f"  Transaction file: {batch.transaction_file_name}")
        print(f"  Transaction hash: {batch.transaction_hash}")
        print(f"  Confirmed at: {batch.confirmed_at}")
    
    # Check all transactions
    total_txns = db.query(func.count(Transaction.id)).scalar()
    print(f"\nTotal transactions in DB: {total_txns}")
    
    # Group by match_status
    match_statuses = db.query(Transaction.match_status, func.count(Transaction.id)).group_by(Transaction.match_status).all()
    print(f"\nTransaction match status breakdown:")
    for status, count in match_statuses:
        print(f"  {status}: {count}")
    
    # Group by transaction_type
    type_counts = db.query(Transaction.transaction_type, func.count(Transaction.id)).group_by(Transaction.transaction_type).all()
    print(f"\nTransaction type breakdown:")
    for t, count in type_counts:
        print(f"  {t}: {count}")
    
    # Check transactions for specific folios
    from mfd_dashboard.benchmark_graph import get_benchmark_graph
    graph = get_benchmark_graph(db)
    
    # Get first 5 insufficient history folios
    insufficient = []
    for cluster in graph['clusters']:
        for f in cluster['folios']:
            if f['performance'] == 'insufficient_history':
                insufficient.append(f['folio_number'])
                if len(insufficient) >= 10:
                    break
        if len(insufficient) >= 10:
            break
    
    print(f"\nSample insufficient folios: {insufficient}")
    
    for folio_num in insufficient:
        from mfd_dashboard.db.models import Folio
        folio = db.query(Folio).filter(Folio.folio_number == folio_num).first()
        if folio:
            txns = db.query(Transaction).filter(Transaction.folio_id == folio.id).all()
            print(f"\nFolio {folio_num}: {len(txns)} transactions")
            for t in txns[:5]:
                print(f"  {t.transaction_date} | {t.transaction_type:15} | {t.amount} | {t.units} | match_status={t.match_status}")
        else:
            print(f"\nFolio {folio_num}: NOT FOUND IN DB")

finally:
    db.close()