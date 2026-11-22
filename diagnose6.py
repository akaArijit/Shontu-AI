import requests

# Check clients API
r = requests.get('http://127.0.0.1:8000/api/v1/clients')
data = r.json()
print('Clients API response keys:', data.keys())
print('Clients count:', len(data.get('clients', [])))
for c in data.get('clients', [])[:5]:
    print('  id=%s, name=%s, folio_count=%s' % (c['id'], c['name'], c['folio_count']))

# Search for ARIJIT
for c in data.get('clients', []):
    if 'arijit' in c['name'].lower():
        print('  FOUND ARIJIT: id=%s, name=%s, folio_count=%s' % (c['id'], c['name'], c['folio_count']))

# Check graph filter by client
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph?client=43')
print('\nGraph with client=43:')
data = r.json()
summary = data.get('summary', {})
for k, v in summary.items():
    print('  %s: %s' % (k, v))

# Check the folios in the graph for this client
for cluster in data.get('clusters', []):
    for f in cluster['folios']:
        if f['client_name'] == 'ARIJIT DE':
            print('  Folio in graph: %s, benchmark=%s, performance=%s' % (f['folio_number'], f['benchmark_name'], f['performance']))