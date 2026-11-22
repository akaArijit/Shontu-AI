import time
import requests
import json

# Test cold cache - first clear the cache
# We'll just measure the API directly multiple times

print("=== Graph API Timing Analysis ===")
print()

# First call - should be cold cache (or at least we'll measure the first call)
print("=== First call (cold) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t1 = time.time() - start
data = r.json()
print(f'Total time: {t1:.4f}s')
print(f'Response size: {len(r.content)} bytes')
print(f'Clusters: {data["summary"]["benchmarks"]}')
print(f'Folios: {data["summary"]["folios"]}')

# Second call - should be cached
print()
print("=== Second call (cached) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t2 = time.time() - start
print(f'Total time: {t2:.4f}s')
print(f'Response size: {len(r.content)} bytes')

# Third call - confirm cache
print()
print("=== Third call (cached) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t3 = time.time() - start
print(f'Total time: {t3:.4f}s')

print()
print("=== Summary ===")
print(f"Cold (first):   {t1:.4f}s")
print(f"Cached (2nd):   {t2:.4f}s")
print(f"Cached (3rd):   {t3:.4f}s")
print(f"Cache speedup:  {t1/t2:.1f}x")