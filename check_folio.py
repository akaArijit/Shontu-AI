import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark
from sqlalchemy import select
from sqlalchemy.orm import joinedload

db = SessionLocal()
try:
    folios = db.scalars(
        select(Folio)
        .options(
            joinedload(Folio.scheme).joinedload(Folio.scheme.benchmark)
        )
    ).all()
    
    for folio in folios:
        if folio.scheme and folio.scheme.benchmark:
            if folio.scheme.benchmark.benchmark_name == 'Nifty Midcap 150 TRI':
                bm_name = folio.scheme.benchmark.benchmark_name
                norm = __import__('mfd_dashboard.ingest.values', fromlist=['normalize_header']).normalize_header(bm_name)
                print(f'Folio: {folio.folio_number}')
                print(f'  Benchmark name: {bm_name!r}')
                print(f'  Normalized: {norm!r}')
                break
finally:
    db.close()