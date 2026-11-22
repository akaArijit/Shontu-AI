import requests
import time

# Test the Graph API directly
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
print(f'Graph API: {time.time() - start:.2f}s')
print(f'Response size: {len(r.content)} bytes')
data = r.json()
print(f'Clusters: {len(data.get("clusters", []))}')
print(f'Folios: {data.get("summary", {}).get("folios", 0)}')
print(f'Benchmarks: {data.get("summary", {}).get("benchmarks", 0)}')

# Test the API payload size
import json
payload = json.dumps(data)
print(f'Payload size: {len(payload)} bytes ({len(payload)/1024/1024:.2f} MB)')