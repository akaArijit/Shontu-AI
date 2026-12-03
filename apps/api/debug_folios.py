from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Scheme, SchemeBenchmark
from sqlalchemy import select
from sqlalchemy.orm import joinedload

db = SessionLocal()

result = db.execute(select(Folio).options(
    joinedload(Folio.scheme).joinedload(Scheme.benchmark),
    joinedload(Folio.client),
    joinedload(Folio.transactions)
))
rows = result.unique().all()

print(f"Total rows: {len(rows)}")
if rows:
    row = rows[0]
    print(f"Row type: {type(row)}")
    print(f"Row keys: {row._fields if hasattr(row, '_fields') else 'N/A'}")
    for i in range(len(row)):
        val = row[i]
        print(f"  [{i}] type={type(val)} value={val}")

db.close()