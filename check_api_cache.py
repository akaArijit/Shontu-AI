import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.cache import get_benchmark_levels_cache, _benchmark_levels_cache
from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.session import init_db
from mfd_dashboard.core.paths import ensure_directories

# Check if the global cache has anything
print("=== Global cache state ===")
print(f"_benchmark_levels_cache: {_benchmark_levels_cache}")
if _benchmark_levels_cache:
    print(f"  data type: {type(_benchmark_levels_cache.data)}")
    if isinstance(_benchmark_levels_cache.data, dict):
        print(f"  data keys: {len(_benchmark_levels_cache.data)}")
    else:
        print(f"  data: {_benchmark_levels_cache.data}")

# Now call load_benchmark_levels using a fresh session
print("\n=== Calling load_benchmark_levels ===")
db = SessionLocal()
try:
    result = load_benchmark_levels(db)
    print(f"Result: {len(result)} keys")
    for k in sorted(result.keys())[:5]:
        print(f"  {k}: {len(result[k])} levels")
finally:
    db.close()

# Check cache again
print("\n=== Global cache state after call ===")
print(f"_benchmark_levels_cache: {_benchmark_levels_cache}")
if _benchmark_levels_cache and isinstance(_benchmark_levels_cache.data, dict):
    print(f"  data keys: {len(_benchmark_levels_cache.data)}")