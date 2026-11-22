import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import text

db = SessionLocal()
try:
    result = db.execute(text("""
        SELECT DISTINCT sb.benchmark_name, bm.benchmark_name_key, sb.status
        FROM scheme_benchmarks sb
        LEFT JOIN benchmark_levels bm ON sb.benchmark_name = bm.benchmark_name
        ORDER BY sb.benchmark_name
    """)).fetchall()
    
    for row in db.execute(text("""
        SELECT DISTINCT sb.benchmark_name, bm.benchmark_name_key, sb.status
        FROM scheme_benchmarks sb
        LEFT JOIN benchmark_levels bm ON sb.benchmark_name = bm.benchmark_name
        ORDER BY sb.benchmark_name
    """)).fetchall():
        bm_name, bm_key, status = row
        norm = normalize_header(bm_name)
        if bm_key is None:
            print(f'Scheme benchmark: {bm_name!r} -> normalized: {norm!r}, NO MATCH in DB, status: {status!r}')
        elif norm != bm_key:
            print(f'Scheme benchmark: {bm_name!r} -> normalized: {norm!r}, stored: {bm_key!r}, status: {status!r}')
            print(f'  MISMATCH: normalized {norm!r} != stored {bm_key!r}')
        else:
            print(f'Scheme benchmark: {bm_name!r} -> normalized: {norm!r}, stored: {bm_key!r}, status: {status!r}')
finally:
    db.close()