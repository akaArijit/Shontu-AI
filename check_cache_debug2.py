import sys
sys.path.insert(0, 'apps/api/src')

# Import the cache module directly
import mfd_dashboard.cache as cache_module

print("=== Direct cache test ===")
print(f"Initial _benchmark_levels_cache: {cache_module._benchmark_levels_cache}")

# Try to set a value directly
test_data = {"test": "data"}
print(f"\nSetting cache with: {test_data}")
cache_module.set_benchmark_levels_cache(test_data)

print(f"After set, _benchmark_levels_cache: {cache_module._benchmark_levels_cache}")
if cache_module._benchmark_levels_cache:
    print(f"  data: {cache_module._benchmark_levels_cache.data}")

# Now try to get it
cached = cache_module.get_benchmark_levels_cache()
print(f"\nget_benchmark_levels_cache(): {cached}")

# Check if the module is the same
print(f"\nModule id: {id(cache_module)}")
print(f"Module file: {cache_module.__file__}")