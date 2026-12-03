from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.db.session import get_db
db = next(get_db())
graph = get_benchmark_graph(db)
print('Graph summary folios:', graph['summary']['folios'])
print('Total clusters:', len(graph['clusters']))
total_folios = sum(len(c['folios']) for c in graph['clusters'])
print('Total folios in clusters:', total_folios)
for c in graph['clusters']:
    if c['folios']:
        print(f'  {c["name"]}: {len(c["folios"])} folios')