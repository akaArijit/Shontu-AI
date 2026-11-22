import requests
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
print('Status:', r.status_code)
data = r.json()
summary = data.get('summary', {})
print('Graph summary:')
for k, v in summary.items():
    print(f'  {k}: {v}')

# Check Nifty 500 TRI cluster
for cluster in data.get('clusters', []):
    if cluster['name'] == 'Nifty 500 TRI':
        stats = cluster['stats']
        print('\nNifty 500 TRI cluster stats:')
        for k, v in stats.items():
            print(f'  {k}: {v}')
        print('  First 5 folios:')
        for f in cluster['folios'][:5]:
            print(f'    folio={f["folio_number"]}, client={f["client_name"]}, aum={f["aum"]}, xirr={f["xirr"]}, benchmark_xirr={f["benchmark_xirr"]}, folio_comparison_return={f["folio_comparison_return"]}, benchmark_difference={f["benchmark_difference"]}, benchmark_comparison_status={f["benchmark_comparison_status"]}, performance={f["performance"]}')
        break