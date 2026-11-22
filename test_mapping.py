import requests
import time

print('=== Benchmark Mappings API Detail ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings', timeout=60)
t = time.time() - start
data = r.json()
print(f'Time: {t:.4f}s')
print(f'Mappings count: {len(data.get("mappings", []))}')
print(f'Summary: {data.get("summary", {})}')

# Check individual mappings
print()
print('=== Testing individual mappings ===')
for m in data.get('mappings', [])[:3]:
    print(f'  {m["scheme_name"]}: benchmark={m.get("benchmark_name")}, status={m.get("status")}')