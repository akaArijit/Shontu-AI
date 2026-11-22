import requests
import time

# Check graph API before refresh
print('=== Graph API before refresh ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
t = time.time() - start
data = r.json()
print('Graph API: {:.4f}s'.format(t))
print('Summary: {}'.format(data['summary']))

# Refresh benchmark data (this should invalidate cache)
print('\n=== Refreshing benchmark data ===')
start = time.time()
r = requests.post(
    'http://127.0.0.1:8000/api/v1/benchmarks/levels/refresh',
    json={'years': 1}
)
t = time.time() - start
print('Refresh status:', r.status_code)
print('Refresh time: {:.4f}s'.format(t))
print('Response:', r.json())

# Check graph API after refresh (should invalidate cache)
print('\n=== Graph API after refresh ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
t = time.time() - start
data = r.json()
print('Graph API: {:.4f}s'.format(t))
print('Summary: {}'.format(data['summary']))