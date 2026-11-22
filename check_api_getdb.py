import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.cache import get_benchmark_levels_cache, _benchmark_levels_cache, invalidate_benchmark_levels_cache
from mfd_dashboard.benchmark_data import load_benchmark_levels, benchmark_level_summaries
from mfd_dashboard.db.session import get_db
from mfd_dashboard.core.paths import ensure_directories
from mfd_dashboard.db.session import init_db

# Simulate API startup
print("=== Simulating API startup ===")
ensure_directories()
init_db()

# Test using get_db() like the API does
print("\n=== Test using get_db() generator ===")
db_gen = get_db()
db = next(db_gen)

try:
    # First call
    print("\n=== Call 1: load_benchmark_levels (via get_db) ===")
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
    for k in sorted(levels.keys())[:5]:
        print(f"  {k}: {len(levels[k])} levels")
finally:
    try:
        next(db_gen)
    except StopIteration:
        pass

# Second call with fresh get_db
print("\n=== Call 2: load_benchmark_levels (fresh get_db) ===")
db_gen = get_db()
db = next(db_gen)
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
finally:
    try:
        next(db_gen)
    except StopIteration:
        pass

# Check global cache
from mfd_dashboard.cache import _benchmark_levels_cache
print(f"\nGlobal cache: {_benchmark_levels_cache}")
if _benchmark_levels_cache and isinstance(_benchmark_levels_cache.data, dict):
    print(f"  Keys: {len(_benchmark_levels_cache.data)}")

# Now test with a completely new get_db (like a new request)
print("\n=== Call 3: load_benchmark_levels (new get_db, simulating new request) ===")
db_gen = get_db()
db = next(db_gen)
try:
    levels = load_benchmark_levels(db)
    print(f"load_benchmark_levels: {len(levels)} keys")
finally:
    try:
        next(db_gen)
    except StopIteration:
        pass

# Check global cache again
print(f"\nGlobal cache after: {_benchmark_levels_cache}")
if _benchmark_levels_cache and isinstance(_benchmark_levels_cache.data, dict):
    print(f"  Keys: {len(_benchmark_levels_cache.data)}")