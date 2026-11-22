import sqlite3
import requests

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM folios WHERE first_investment_date IS NOT NULL')
print('Folios with first_investment_date:', cursor.fetchone()[0])

cursor.execute('SELECT COUNT(DISTINCT f.id) FROM folios f JOIN transactions t ON t.folio_id = f.id')
print('Folios with at least one linked transaction:', cursor.fetchone()[0])

# Check graph API for Nifty 500 TRI
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
result = r.json()
for c in result['clusters']:
    if 'Nifty 500 TRI' in c['name']:
        stats = c['stats']
        print(f'Nifty 500 TRI nucleus: folios={stats["folio_count"]}, avg_folio={stats.get("average_folio_return")}, avg_tri={stats.get("benchmark_tri_return")}, tri_note={stats.get("benchmark_tri_return_note")}')

# Check TRI refresh endpoint
r = requests.post('http://127.0.0.1:8000/api/v1/benchmarks/levels/refresh', json={'years': 10})
print(f'TRI refresh status: {r.status_code}')
print(f'TRI refresh response: {r.text[:500]}')

# Check if route exists
r = requests.get('http://127.0.0.1:8000/openapi.json')
openapi = r.json()
paths = openapi.get('paths', {})
for path in sorted(paths.keys()):
    if 'refresh' in path.lower() or 'benchmarks/levels' in path:
        methods = list(paths[path].keys())
        print(f'  {methods} {path}')