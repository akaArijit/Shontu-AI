import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_data import load_benchmark_levels, benchmark_level_summaries
from mfd_dashboard.cache import get_benchmark_levels_cache, set_benchmark_levels_cache, invalidate_benchmark_levels_cache

# First, invalidate cache
invalidate_benchmark_levels_cache()
print("Cache invalidated")

# Test 1: Fresh SessionLocal like standalone script
print("\n=== Test 1: Fresh SessionLocal (standalone script style) ===")
db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
    for k in sorted(levels.keys())[:5]:
        print(f"  {k}: {len(levels[k])} levels")
finally:
    db.close()

# Test 2: Same session, call again (should hit cache)
print("\n=== Test 2: Same session, second call (should hit cache) ===")
db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
finally:
    db.close()

# Test 3: Fresh session again
print("\n=== Test 3: Fresh SessionLocal again ===")
db = SessionLocal()
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
finally:
    db.close()

# Test 4: benchmark_level_summaries
print("\n=== Test 4: benchmark_level_summaries ===")
db = SessionLocal()
try:
    summaries = benchmark_level_summaries(db)
    print(f"benchmark_level_summaries: {len(summaries)} summaries")
finally:
    db.close()