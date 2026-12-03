from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Scheme

db = SessionLocal()
try:
    folios = db.query(Folio).join(Scheme).filter(Scheme.name == 'Mahindra Manulife Ultra Short Term Fund Reg (G)').all()
    for f in folios:
        print(f'folio_number: {repr(f.folio_number)} len={len(f.folio_number)}')
        print(f'  hex: {f.folio_number.encode("utf-8").hex()}')
finally:
    db.close()