import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.db.session import SessionLocal

db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print('load_benchmark_levels keys:')
    for k in sorted(levels.keys()):
        print('  "{}"'.format(k))
finally:
    db.close()