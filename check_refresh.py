import requests
import json

# Check if the refresh endpoint exists
r = requests.get('http://127.0.0.1:8000/openapi.json', timeout=10)
openapi = r.json()
paths = openapi.get('paths', {})
for path in sorted(paths.keys()):
    if 'refresh' in path.lower() or 'benchmarks/levels' in path:
        methods = list(paths[path].keys())
        print(f'{methods} {path}')

# Try the refresh endpoint
r = requests.post('http://127.0.0.1:8000/api/v1/benchmarks/levels/refresh', json={'years': 10}, timeout=30)
print(f'TRI refresh status: {r.status_code}')
print(f'TRI refresh response: {r.text[:500]}')