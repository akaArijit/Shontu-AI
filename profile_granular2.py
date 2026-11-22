import time
import requests

print("=== Breaking down Graph API cold request ===")

# First, let's test the components individually
print("=== 1. Dashboard (first) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
t = time.time() - start
print(f'  Dashboard: {t:.4f}s, Folios: {len(r.json().get("folios", []))}')

# Benchmark levels
print("\n=== 2. Benchmark Levels (first) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t = time.time() - start
print(f'  Benchmark Levels: {t:.4f}s')

# Benchmark levels second call (should be cached?)
print("\n=== Benchmark Levels (second) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t = time.time() - start
print(f'  Second call: {t:.4f}s')

# Now test Graph API - but let's clear cache first by waiting or we can't easily
# Instead, let's trace what happens in the Graph API by measuring sub-components

# Test the coverage API
print("\n=== Coverage API (first) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
data = r.json()
print(f'  Coverage: {t:.4f}s, Series: {len(data.get("series", []))}')

# Coverage second call
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
print(f'  Coverage (2nd): {t:.4f}s')

# Now let's look at the Graph API more carefully
# The Graph API does: dashboard + levels + coverage + TRI calculations
print("\n=== Graph API Cold (after clearing caches mentally) ===")
# We can't easily clear server cache, but we can measure the components

# Test the TRI calculations specifically
print("\n=== TRI Calculations (part of Graph) ===")
# The Graph API does TRI calculations for each folio with comparison_rows
# Let's estimate: 2015 folios, ~100 with transactions, TRI calc per folio

# Test the Graph API first call
print("\n=== Graph API First Call ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
data = r.json()
print(f'  Graph API cold: {t:.4f}s')
print(f'  Clusters: {len(data.get("clusters", []))}')
print(f'  Folios: {data["summary"]["folios"]}')
print(f'  Payload: {len(r.content)/1024/1024:.2f} MB')

# Second call (cached)
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
print(f'Cached: {t:.4f}s')

# Third call
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
print(f'Cached (2): {t:.4f}s')