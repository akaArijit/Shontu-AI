from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction, Scheme
from sqlalchemy import func

db = SessionLocal()
try:
    total_folios = db.query(func.count(Folio.id)).scalar()
    print(f"Total folios: {total_folios}")
    
    folios_with_txns = db.query(func.count(func.distinct(Transaction.folio_id))).filter(Transaction.folio_id.isnot(None)).scalar()
    print(f"Folios with at least 1 transaction: {folios_with_txns}")
    print(f"Folios WITHOUT transactions: {total_folios - folios_with_txns}")
    
    from mfd_dashboard.benchmark_graph import get_benchmark_graph
    graph = get_benchmark_graph(db)
    
    insufficient = []
    for cluster in graph['clusters']:
        for f in cluster['folios']:
            if f['performance'] == 'insufficient_history':
                insufficient.append(f)
    
    print(f"\nInsufficient history folios: {len(insufficient)}")
    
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
    
    # List folios with matched transactions
    matched_folios = db.query(Folio.folio_number, Scheme.name, func.count(Transaction.id)).join(Transaction, Transaction.folio_id == Folio.id).join(Scheme, Scheme.id == Folio.scheme_id).filter(Transaction.match_status == 'matched').group_by(Folio.id, Scheme.name).all()
    print(f"\nFolios with matched transactions: {len(matched_folios)}")
    for f_num, scheme, count in matched_folios[:20]:
        print(f"  {f_num} | {scheme} | {count} txns")
    
    # Check the 3 insufficient folios that DO have transactions
    print(f"\nInsufficient folios WITH transactions:")
    for f in insufficient:
        folio = db.query(Folio).filter(Folio.folio_number == f['folio_number']).first()
        if folio:
            txn_count = db.query(func.count(Transaction.id)).filter(Transaction.folio_id == folio.id).scalar()
            if txn_count > 0:
                txns = db.query(Transaction).filter(Transaction.folio_id == folio.id).all()
                print(f"  {f['folio_number']} | {f['scheme_name']} | {f['benchmark_name']} | {txn_count} txns")
                for t in txns:
                    print(f"    {t.transaction_date} | {t.transaction_type:15} | {t.amount} | {t.units} | match={t.match_status} | type_raw={t.transaction_type_raw}")

finally:
    db.close()