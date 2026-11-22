import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.dashboard import get_dashboard

db = SessionLocal()
try:
    result = get_dashboard(db)
    for f in result['folios']:
        if f.get('comparison_type') == 'real_comparison' and f.get('folio_number') == "'1000145221":
            print('folio_units:', f.get('folio_units'))
            print('imported_units:', f.get('imported_units'))
            break
finally:
    db.close()