import requests

# Test graph with client filter for ARIJIT DE (client_id=43)
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph?client=43')
data = r.json()
summary = data.get('summary', {})
print('Graph with client=43 (ARIJIT DE):')
for k, v in summary.items():
    print('  %s: %s' % (k, v))

# Check folios
for cluster in data.get('clusters', []):
    for f in cluster['folios']:
        if f['client_name'] == 'ARIJIT DE':
            print("  Folio: %s, benchmark=%s, performance=%s, comparison=%s" % (f['folio_number'], f['benchmark_name'], f['performance'], f['benchmark_comparison_status']))