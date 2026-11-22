import time
import requests
import json

# Test the Dashboard API directly to see its contribution
print("=== Dashboard API ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
t = time.time() - start
data = r.json()
print(f'Dashboard API: {t:.4f}s')
print(f'  Folios in dashboard: {len(data.get("folios", []))}')

# Test Graph API with detailed timing
print("\n=== Graph API Detailed ===")

# First invalidate cache to ensure cold start
# We can't easily invalidate from outside, so we'll just measure the first call

print("\n=== First call (cold) ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t1 = time.time() - start
data = r.json()
print(f'Total time: {t1:.4f}s')
print(f'Response size: {len(r.content)} bytes')

# Let's also test the benchmark levels loading
print("\n=== Benchmark Levels ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t = time.time() - start
data = r.json()
print(f'Benchmark Levels: {t:.4f}s')
print(f'  Summaries: {len(data.get("summaries", []))}')
print(f'  Total levels: {data.get("total_levels", 0)}')

# Test the benchmark coverage API
print("\n=== Benchmark Coverage ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
data = r.json()
print(f'Benchmark Coverage: {t:.4f}s')
print(f'  Schemes total: {data.get("summary", {}).get("schemes_total", 0)}')

# Test the mappings API
print("\n=== Benchmark Mappings ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings', timeout=60)
t = time.time() - start
data = r.json()
print(f'Benchmark Mappings: {t:.4f}s')
print(f'  Mappings: {len(data.get("mappings", []))}')