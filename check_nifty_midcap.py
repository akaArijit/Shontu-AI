import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import BenchmarkLevel
from sqlalchemy import select

db = SessionLocal()
try:
    from mfd_dashboard.db.models import BenchmarkLevel
    from sqlalchemy import select
    result = list(__import__('mfd_dashboard.db.session', fromlist=['SessionLocal']).SessionLocal().scalars(
        select(__import__('mfd_dashboard.db.models', fromlist=['BenchmarkLevel']).BenchmarkLevel).order_by(
            __import__('mfd_dashboard.db.models', fromlist=['BenchmarkLevel']).BenchmarkLevel.benchmark_name_key,
            __import__('mfd_dashboard.db.models', fromlist=['BenchmarkLevel']).BenchmarkLevel.level_date,
        )
    ))
    
    # Check for nifty midcap 150 tri
    found = False
    for item in result:
        if item.benchmark_name_key == 'nifty midcap 150 tri':
            print(f'Found nifty midcap 150 tri: {item.benchmark_name_key!r}')
            print(f'  Levels count: {len([r for r in result if r.benchmark_name_key == "nifty midcap 150 tri"])}')
            found = True
            break
    if not found:
        print('nifty midcap 150 tri NOT FOUND in database')
    
    # Check all keys
    keys = set(item.benchmark_name_key for item in result)
    print(f'Total unique keys: {len(keys)}')
    for k in sorted(keys):
        print(f'  {k!r}')
finally:
    pass