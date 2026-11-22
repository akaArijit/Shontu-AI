import requests
import json

# Check the graph API after fix
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
result = r.json()
print('Graph API summary:', json.dumps(result['summary'], indent=2))
print()
print('Number of clusters:', len(result['clusters']))
for c in result['clusters'][:15]:
    stats = c['stats']
    print(f'  {c["name"]}: folios={stats["folio_count"]}, avg_folio={stats.get("average_folio_return")}, avg_bench={stats.get("average_benchmark_return")}, avg_tri={stats.get("benchmark_tri_return")}, tri_note={stats.get("benchmark_tri_return_note")}')