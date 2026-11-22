import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.ingest.values import normalize_header
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from mfd_dashboard.db.base import Base

engine = create_engine('sqlite:///data/local/mfd.sqlite3')
Base.metadata.create_all(engine)

with Session(engine) as db:
    levels = load_benchmark_levels(db)
    print('Loaded benchmark_levels keys (first 10):')
    for k in list(levels.keys())[:10]:
        print('  ', k, '->', len(levels[k]), 'levels')
    
    # Check lookup for Nifty 500 TRI
    key = normalize_header('Nifty 500 TRI')
    print('\nLookup key for "Nifty 500 TRI":', key)
    print('Found:', key in levels)
    if key in levels:
        print('  Levels count:', len(levels[key]))
        # Check first and last date
        dates = sorted(levels[key].keys())
        print('  Date range:', dates[0], 'to', dates[-1])
    
    # Check a few more
    for name in ['Nifty 50 TRI', 'Nifty LargeMidcap 250 TRI', 'Nifty Bank TRI', 'Nifty Healthcare TRI']:
        key = normalize_header(name)
        print(f'\nLookup key for "{name}": {key}')
        print(f'  Found: {key in levels}')
        if key in levels:
            print(f'  Levels count: {len(levels[key])}')
            dates = sorted(levels[key].keys())
            print(f'  Date range: {dates[0]} to {dates[-1]}')