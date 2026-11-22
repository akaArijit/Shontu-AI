import time
import requests

# Test the Graph API with more granular timing
# We'll use the API endpoints to understand the breakdown

print("=== Step-by-step Graph API Analysis ===")

# 1. Test just the dashboard endpoint (which graph calls internally)
print("=== Dashboard API ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
t = time.time() - start
data = r.json()
print(f'Total: {t:.4f}s')
print(f'  Folios: {len(data.get("folios", []))}')
print(f'  Clients: {len(data.get("clients", []))}')

# 2. Test benchmark levels
print("\n=== Benchmark Levels ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t = time.time() - start
data = r.json()
print(f'Total: {t:.4f}s')
print(f'  Summaries: {len(data.get("summaries", []))}')
print(f'  Total levels: {data.get("total_levels", 0)}')

# 3. Test benchmark levels with timing breakdown - check if the levels are cached
print("\n=== Benchmark Levels (second call) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t = time.time() - start
print(f'Second call: {t:.4f}s')

# 3. Test the graph API step by step by examining what get_dashboard does
# Let's also check the benchmark levels loading directly

print("\n=== Graph API - First call (cold) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
data = r.json()
print(f'Total: {t:.4f}s')
print(f'  Clusters: {len(data.get("clusters", []))}')
print(f'  Folios: {data["summary"]["folios"]}')

# Second call - should be cached
print("\n=== Graph API (cached) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
print(f'Cached: {t:.4f}s')

# Test the benchmark levels cache
print("\n=== Benchmark Levels (third call - check cache) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t = time.time() - start
print(f'Third call: {t:.4f}s')

# Check the benchmark graph cache behavior
print("\n=== Graph API (second cached call) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
print(f'Cached (2nd): {t:.4f}s')

# Test the benchmark coverage API
print("\n=== Benchmark Coverage (first) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
print(f'Coverage: {t:.4f}s')

print("\n=== Benchmark Coverage (second - cached?) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
print(f'Coverage (2nd): {t:.4f}s')