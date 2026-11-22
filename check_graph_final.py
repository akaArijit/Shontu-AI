import requests

r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=30)
result = r.json()
for c in result['clusters']:
    if 'Nifty 500 TRI' in c['name']:
        stats = c['stats']
        print(f'Nifty 500 TRI: folios={stats["folio_count"]}, avg_folio={stats.get("average_folio_return")}, avg_tri={stats.get("benchmark_tri_return")}, tri_note={stats.get("benchmark_tri_return_note")}')