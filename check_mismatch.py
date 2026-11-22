import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import text

db = SessionLocal()
try:
    result = db.execute(text("SELECT DISTINCT benchmark_name_key, benchmark_name FROM benchmark_levels ORDER BY benchmark_name_key")).fetchall()
    for key, name in result:
        norm = normalize_header(name)
        if norm != key:
            print(f'MISMATCH: name={name!r}, key={key!r}, normalized={norm!r}')
        else:
            pass  # print(f'OK: {name} -> {key}')
finally:
    db.close()