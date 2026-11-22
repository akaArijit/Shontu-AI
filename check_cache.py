import requests
import time

# Check current mapping for a scheme
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings')
mappings = r.json()
print('Total mappings:', len(mappings['mappings']))

# Check structure
print('First mapping keys:', list(mappings['mappings'][0].keys()) if mappings['mappings'] else 'none')

# Find a reviewed mapping
for m in mappings['mappings'][:5]:
    print('  {}: {}'.format(m['scheme_name'], m['benchmark_name']))

# Check graph API before change
print('\n=== Graph API before change ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
t = time.time() - start
data = r.json()
print('Graph API: {:.4f}s'.format(t))
print('Summary: {}'.format(data['summary']))

# Make a mapping change (update a scheme's benchmark)
scheme_id = mappings['mappings'][0]['scheme_id'] if mappings['mappings'] else None

if scheme_id:
    print('\n=== Making mapping change for scheme_id: {} ==='.format(scheme_id))
    # Change to a different benchmark
    r = requests.patch(
        'http://127.0.0.1:8000/api/v1/benchmark-mappings/{}'.format(scheme_id),
        json={'benchmark_name': 'Nifty 50 TRI'}
    )
    print('Mapping change status:', r.status_code)
    print('Response:', r.json())
    
    # Check graph API after change (should invalidate cache)
    print('\n=== Graph API after change ===')
    start = time.time()
    r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
    t = time.time() - start
    data = r.json()
    print('Graph API: {:.4f}s'.format(t))
    print('Summary: {}'.format(data['summary']))
else:
    print('No mapping found to test')