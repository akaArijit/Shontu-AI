import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.cache import get_benchmark_levels_cache, _benchmark_levels_cache, invalidate_benchmark_levels_cache
from mfd_dashboard.benchmark_data import load_benchmark_levels, benchmark_level_summaries
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.session import init_db
from mfd_dashboard.core.paths import ensure_directories

# Simulate API startup
print("=== Simulating API startup ===")
ensure_directories()
init_db()

# First, call benchmark_level_summaries (like benchmark_graph does)
print("\n=== Call 1: benchmark_level_summaries ===")
db = SessionLocal()
try:
    summaries = benchmark_level_summaries(db)
    print(f"benchmark_level_summaries: {len(summaries)} summaries")
finally:
    db.close()

# Then call load_benchmark_levels (like benchmark_graph does)
print("\n=== Call 2: load_benchmark_levels (first call) ===")
db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
    for k in sorted(levels.keys())[:5]:
        print(f"  {k}: {len(levels[k])} levels")
finally:
    db.close()

# Call again (should hit cache)
print("\n=== Call 3: load_benchmark_levels (second call, should hit cache) ===")
db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
finally:
    db.close()

# Check global cache state
from mfd_dashboard.cache import _benchmark_levels_cache
print(f"\nGlobal cache: {_benchmark_levels_cache}")
if _benchmark_levels_cache and isinstance(_benchmark_levels_cache.data, dict):
    print(f"  Keys: {len(_benchmark_levels_cache.data)}")

# Now simulate dashboard call
print("\n=== Call 4: load_benchmark_levels (simulating dashboard) ===")
db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
finally:
    db.close()