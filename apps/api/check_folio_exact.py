from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio
from sqlalchemy import func

db = SessionLocal()
try:
    target = "'1001556411'"
    folios = db.query(Folio).filter(Folio.folio_number == target).all()
    print(f'Exact match with quotes count: {len(folios)}')
    for f in folios:
        print(f'  Found: {repr(f.folio_number)}')
finally:
    db.close()