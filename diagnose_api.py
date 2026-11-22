import requests
import json

# Check the graph API
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
result = r.json()
print('Graph API summary:', json.dumps(result['summary'], indent=2))
print()
print('Number of clusters:', len(result['clusters']))
for c in result['clusters'][:15]:
    stats = c['stats']
    print(f'  {c["name"]}: folios={stats["folio_count"]}, avg_folio={stats.get("average_folio_return")}, avg_bench={stats.get("average_benchmark_return")}, avg_tri={stats.get("benchmark_tri_return")}, tri_note={stats.get("benchmark_tri_return_note")}')

# Check the dashboard API for specific folios
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
result = r.json()
print('\nTotal folios:', len(result['folios']))

# Check folios with Nifty 500 TRI
print('\nFolios with Nifty 500 TRI:')
for f in result['folios']:
    if f['benchmark_name'] == 'Nifty 500 TRI':
        print(f"  Folio: {f['folio_number']}, client: {f['client_name']}, status: {f['benchmark_comparison_status']}, tri_return: {f.get('benchmark_tri_return')}, tri_diff: {f.get('benchmark_tri_difference')}, note: {f.get('benchmark_comparison_note')}")

# Check folios with Nifty 50 TRI
print('\nFolios with Nifty 50 TRI:')
for f in result['folios']:
    if f['benchmark_name'] == 'Nifty 50 TRI':
        print(f"  Folio: {f['folio_number']}, client: {f['client_name']}, status: {f['benchmark_comparison_status']}, tri_return: {f.get('benchmark_tri_return')}, tri_diff: {f.get('benchmark_tri_difference')}, note: {f.get('benchmark_comparison_note')}")

# Check benchmarks coverage
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage')
result = r.json()
print('\nCoverage summary:', json.dumps(result['summary'], indent=2))
for s in result['series'][:15]:
    print(f'  {s["benchmark_name"]}: {s["coverage_status"]}, schemes={s["scheme_count"]}, folios={s["folio_count"]}, required={s["required_date_count"]}, available={s["available_date_count"]}, missing={s["missing_date_count"]}')

# Check TRI refresh endpoint
r = requests.post('http://127.0.0.1:8000/api/v1/benchmarks/refresh/nifty')
print('\nTRI refresh response:', r.status_code, r.json())