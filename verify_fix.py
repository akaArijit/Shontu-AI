import requests
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
data = r.json()
summary = data.get('summary', {})
print('Graph summary:')
for k, v in summary.items():
    print('  %s: %s' % (k, v))

# Check Nifty 500 TRI cluster
for cluster in data.get('clusters', []):
    if cluster['name'] == 'Nifty 500 TRI':
        stats = cluster['stats']
        print('\nNifty 500 TRI cluster stats:')
        for k, v in stats.items():
            print('  %s: %s' % (k, v))
        print('  First 10 folios:')
        for f in cluster['folios'][:10]:
            print('    folio=%s, client=%s, aum=%s, xirr=%s, folio_comparison_return=%s, benchmark_xirr=%s, benchmark_return=%s, benchmark_difference=%s, benchmark_comparison_status=%s, performance=%s' % (f['folio_number'], f['client_name'], f['aum'], f['xirr'], f['folio_comparison_return'], f['benchmark_xirr'], f['benchmark_return'], f['benchmark_difference'], f['benchmark_comparison_status'], f['performance']))
        break

# Check ARIJIT DE folios
print('\n=== ARIJIT DE folios ===')
for cluster in data.get('clusters', []):
    for f in cluster['folios']:
        if f['client_name'] == 'ARIJIT DE':
            print('  folio=%s, benchmark=%s, performance=%s, comparison=%s, xirr=%s, folio_comparison_return=%s, benchmark_return=%s, benchmark_difference=%s' % (f['folio_number'], f['benchmark_name'], f['performance'], f['benchmark_comparison_status'], f['xirr'], f['folio_comparison_return'], f['benchmark_return'], f['benchmark_difference']))