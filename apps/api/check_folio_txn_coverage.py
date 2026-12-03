from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction
from sqlalchemy import func

db = SessionLocal()
try:
    total_folios = db.query(func.count(Folio.id)).scalar()
    print(f"Total folios: {total_folios}")
    
    folios_with_txns = db.query(func.count(func.distinct(Transaction.folio_id))).filter(Transaction.folio_id.isnot(None)).scalar()
    print(f"Folios with at least 1 transaction: {folios_with_txns}")
    
    folios_without_txns = total_folios - folios_with_txns
    print(f"Folios WITHOUT transactions: {folios_without_txns}")
    
    # Check by benchmark
    from mfd_dashboard.benchmark_graph import get_benchmark_graph
    graph = get_benchmark_graph(db)
    
    insufficient = []
    for cluster in graph['clusters']:
        for f in cluster['folios']:
            if f['performance'] == 'insufficient_history':
                insufficient.append(f)
    
    print(f"\nInsufficient history folios: {len(insufficient)}")
    
    # Check how many of those have transactions
    insuff_with_txns = 0
    insuff_without_txns = 0
    for f in insufficient:
        folio = db.query(Folio).filter(Folio.folio_number == f['folio_number']).first()
        if folio:
            txn_count = db.query(func.count(Transaction.id)).filter(Transaction.folio_id == folio.id).scalar()
            if txn_count > 0:
                insuff_with_txns += 1
            else:
                insuff_without_txns += 1
    
    print(f"Insufficient folios with transactions: {insuff_with_txns}")
    print(f"Insufficient folios WITHOUT transactions: {insuff_without_txns}")
    
    # Check all folios with transactions - what types
    from mfd_dashboard.db.models import Transaction
    txn_types = db.query(Transaction.transaction_type, func.count(Transaction.id)).group_by(Transaction.transaction_type).all()
    print(f"\nAll transaction types in DB:")
    for t, count in txn_types:
        print(f"  {t}: {count}")
    
    # Check which folios have the 285 matched transactions
    folios_with_matched = db.query(func.count(func.distinct(Transaction.folio_id))).filter(Transaction.match_status == 'matched').scalar()
    print(f"\nFolios with matched transactions: {folios_with_matched}")
    
    # List folios with matched transactions
    matched_folios = db.query(Folio.folio_number, Folio.scheme_name, func.count(Transaction.id)).join(Transaction).filter(Transaction.match_status == 'matched').group_by(Folio.id).all()
    print(f"\nFolios with matched transactions (top 20):")
    for f_num, scheme, count in matched_folios[:20]:
        print(f"  {f_num} | {scheme} | {count} txns")

finally:
    db.close()