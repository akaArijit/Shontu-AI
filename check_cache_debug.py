import sys
sys.path.insert(0, 'apps/api/src')

# Import the cache module directly
from mfd_dashboard.cache import (
    get_benchmark_levels_cache, 
    set_benchmark_levels_cache, 
    _benchmark_levels_cache,
    CacheEntry,
    BENCHMARK_LEVELS_TTL
)
from datetime import datetime

print("=== Direct cache test ===")
print(f"Initial _benchmark_levels_cache: {_benchmark_levels_cache}")

# Try to set a value directly
test_data = {"test": "data"}
print(f"\nSetting cache with: {test_data}")
set_benchmark_levels_cache(test_data)

print(f"After set, _benchmark_levels_cache: {_benchmark_levels_cache}")
if _benchmark_levels_cache:
    print(f"  data: {_benchmark_levels_cache.data}")
    print(f"  timestamp: {_benchmark_levels_cache.timestamp}")
    print(f"  ttl: {_benchmark_levels_cache.ttl}")

# Now try to get it
cached = get_benchmark_levels_cache()
print(f"\nget_benchmark_levels_cache(): {cached}")