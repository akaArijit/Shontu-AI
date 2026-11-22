import requests
import time

print('=== Coverage API Detail ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
data = r.json()
print(f'Time: {t:.4f}s')
print(f'Keys: {data.keys()}')
print(f'Summary: {data.get("summary", {})}')
print(f'Series count: {len(data.get("series", []))}')

for s in data.get('series', [])[:3]:
    print(f'  {s["benchmark_name"]}: coverage={s.get("coverage_status")}, dates={s.get("date_range")}')

# Test individual series
print()
print('=== Testing individual series ===')
for s in data.get('series', [])[:3]:
    bm = s['benchmark_name']
    print(f'  Testing {bm}...')
    start = time.time()
    r = requests.get(f'http://127.0.0.1:8000/api/v1/benchmarks/coverage/{bm}', timeout=60)
    t = time.time() - start
    print(f'    Time: {t:.4f}s')