import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Scheme
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import select
from sqlalchemy.orm import joinedload

db = SessionLocal()
try:
    folios = db.scalars(
        select(Folio)
        .options(joinedload(Folio.scheme).joinedload(Scheme.benchmark))
    ).all()
    
    benchmarks = set()
    for folio in folios:
        if folio.scheme and folio.scheme.benchmark:
            bm_name = folio.scheme.benchmark.benchmark_name
            normalized = normalize_header(bm_name)
            benchmarks.add((bm_name, normalized))
    
    print('Folio benchmark names and normalized:')
    for bm, norm in sorted(benchmarks):
        print('  "{}" -> "{}"'.format(bm, norm))
finally:
    db.close()