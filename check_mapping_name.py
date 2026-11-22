import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Scheme
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import select
from sqlalchemy.orm import joinedload

db = SessionLocal()
try:
    folio = db.scalars(
        select(Folio)
        .options(joinedload(Folio.scheme).joinedload(Scheme.benchmark))
        .where(Folio.folio_number == "'1000145221")
    ).first()
    
    if folio:
        print('Folio:', folio.folio_number)
        print('Scheme:', folio.scheme.name if folio.scheme else None)
        if folio.scheme and folio.scheme.benchmark:
            print('Mapping benchmark_name:', repr(folio.scheme.benchmark.benchmark_name))
            print('Mapping status:', folio.scheme.benchmark.status)
            print('Normalized:', normalize_header(folio.scheme.benchmark.benchmark_name))
        else:
            print('No benchmark mapping')
    else:
        print('Folio not found')
finally:
    db.close()