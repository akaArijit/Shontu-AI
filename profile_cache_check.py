import time
import requests

# Check if the benchmark levels cache is working
print("=== Benchmark Levels Cache Behavior ===")

# First call
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t1 = time.time() - start
data = r.json()
print(f'First call: {t1:.4f}s, Summaries: {len(data.get("summaries", []))}')

# Immediate second call
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t2 = time.time() - start
print(f'Second call: {t2:.4f}s')

# Third call
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t3 = time.time() - start
print(f'Third call: {t3:.4f}s')

# Check if the cache is actually working by looking at the response headers
print("\n=== Checking Cache Headers ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
print(f'Status: {r.status_code}')
print(f'Headers: {dict(r.headers)}')

# Check the Graph cache behavior
print("\n=== Graph Cache Behavior ===")
# First invalidate by waiting or we can't easily, but let's check the pattern
# First call after a while
import time as time_module
time_module.sleep(2)  # wait a bit
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
print(f'Graph after wait: {t:.4f}s (cold or warm?)')

# Second call immediately
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t2 = time.time() - start
print(f'Graph immediate second: {t2:.4f}s')