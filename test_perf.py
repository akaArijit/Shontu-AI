import requests
import time

print("=== Benchmark Data Page APIs ===")
print()

# Benchmark Levels API
print("=== Benchmark Levels API ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t1 = time.time() - start
data = r.json()
print(f"First call: {t1:.4f}s, Summaries: {len(data.get('summaries', []))}")

start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
t2 = time.time() - start
print(f"Second call (cached): {t2:.4f}s")

# triAvailability
print()
print("=== TRI Availability ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/tri-availability', timeout=60)
t = time.time() - start
data = r.json()
print(f"TRI Availability: {t:.4f}s")
print(f"  Keys: {list(data.keys())[:5]}")
print(f"  Total: {len(data)}")

# Benchmark Mappings
print()
print("=== Benchmark Mappings ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings', timeout=60)
t = time.time() - start
data = r.json()
print(f"Benchmark Mappings: {t:.4f}s, Mappings: {len(data.get('mappings', []))}")

start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings', timeout=60)
t2 = time.time() - start
print(f"Second call (cached): {t2:.4f}s")

# Graph API
print()
print("=== Graph API ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
print(f"Graph API cold: {t:.4f}s")

start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t2 = time.time() - start
print(f"Cached: {t2:.4f}s")

# Dashboard
print()
print("=== Dashboard API ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
t = time.time() - start
print(f"Dashboard cold: {t:.4f}s")

start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
t2 = time.time() - start
print(f"Cached: {t2:.4f}s")

# Coverage
print()
print("=== Coverage ===")
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
print(f"Coverage cold: {t:.4f}s")

start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t2 = time.time() - start
print(f"Cached: {t2:.4f}s")

print()
print("=== Summary ===")