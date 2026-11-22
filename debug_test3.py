import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.dashboard import classify_folio_comparison, _check_history_coverage
from mfd_dashboard.db.models import Folio, Transaction, Scheme, SchemeBenchmark
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import select

db = SessionLocal()
try:
    folios = db.scalars(select(Folio)).all()
    for f in folios:
        print(f.folio_number, f.scheme_id, f.units, f.aum)
finally:
    db.close()