from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction

db = SessionLocal()
try:
    folios_to_check = ["'24967331/49", "'24967376/11", "'1001556411"]
    
    for fn in folios_to_check:
        f = db.query(Folio).filter(Folio.folio_number == fn).first()
        if f:
            txns = db.query(Transaction).filter(Transaction.folio_id == f.id).all()
            print(fn + ": " + str(len(txns)) + " transactions")
            for t in txns:
                print("  " + str(t.transaction_date) + " | " + t.transaction_type + " | " + t.transaction_type_raw + " | " + str(t.amount) + " | " + str(t.units))
        else:
            print(fn + ": FOLIO NOT FOUND")
finally:
    db.close()