from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Scheme

db = SessionLocal()
try:
    folios = db.query(Folio).filter(Folio.folio_number == "'1001556411").all()
    for f in folios:
        print("ID: " + str(f.id) + " | Folio: " + repr(f.folio_number) + " | Scheme: " + (f.scheme.name if f.scheme else "None") + " | Benchmark: " + (f.scheme.benchmark.benchmark_name if f.scheme and f.scheme.benchmark else "None") + " | Client: " + (f.client.name if f.client else "None"))
finally:
    db.close()