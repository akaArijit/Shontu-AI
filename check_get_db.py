import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.ingest.values import normalize_header

# Mimic get_db()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Get a session like the API does
db_gen = get_db()
db = next(db_gen)

try:
    # Call load_benchmark_levels like the API does
    levels = load_benchmark_levels(db)
    print('load_benchmark_levels returned {} keys'.format(len(levels)))
    
    key = normalize_header('Nifty Midcap 150 TRI')
    print('Key in levels:', key in levels)
    if key in levels:
        print('  Levels count:', len(levels[key]))
finally:
    try:
        next(db_gen)
    except StopIteration:
        pass