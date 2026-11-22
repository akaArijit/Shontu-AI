import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import BenchmarkLevel, Folio, Scheme
from sqlalchemy import select
from sqlalchemy.orm import joinedload

db = SessionLocal()
try:
    # Test 1: Load benchmark levels like the dashboard does
    from mfd_dashboard.db.models import BenchmarkLevel
    from sqlalchemy import select
    
    benchmark_levels = {}
    for item in __import__('mfd_dashboard.db.session', fromlist=['SessionLocal']).SessionLocal().scalars(
        select(__import__('mfd_dashboard.db.models', fromlist=['BenchmarkLevel']).BenchmarkLevel).order_by(
            __import__('mfd_dashboard.db.models', fromlist=['BenchmarkLevel']).BenchmarkLevel.benchmark_name_key,
            __import__('mfd_dashboard.db.models', fromlist=['BenchmarkLevel']).BenchmarkLevel.level_date,
        )
    ):
        benchmark_levels.setdefault(item.benchmark_name_key, {})[item.level_date] = item.level
    
    print(f'Benchmark levels loaded: {len(benchmark_levels)} keys')
    
    # Check for Nifty Midcap 150 TRI
    norm_bm = 'nifty midcap 150 tri'
    levels = benchmark_levels.get(norm_bm, {})
    print(f'Levels for nifty midcap 150 tri: {len(levels)} entries')
    if levels:
        print(f'  First date: {list(levels.keys())[0]}, level: {list(levels.values())[0]}')
    else:
        print('  EMPTY!')
    
    # Check what keys exist
    print(f'Keys in benchmark_levels: {list(benchmark_levels.keys())[:10]}')
    
finally:
    pass