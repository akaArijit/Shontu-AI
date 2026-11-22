import requests
import json

# Check the benchmark mappings
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings')
result = r.json()
print('Benchmark mappings:', len(result['mappings']))
for m in result['mappings'][:10]:
    print(f'  Scheme {m["scheme_id"]}: {m["scheme_name"]} -> {m["benchmark_name"]}')

# Check the TRI refresh endpoint path
for path in ['/api/v1/benchmarks/refresh', '/api/v1/benchmarks/refresh/nifty', '/api/v1/benchmark-levels/refresh']:
    r = requests.post(f'http://127.0.0.1:8000{path}')
    print(f'\nPOST {path}: {r.status_code} - {r.json()}')