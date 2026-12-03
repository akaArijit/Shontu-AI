from mfd_dashboard.db.session import get_db
from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.benchmark_graph import get_benchmark_graph

db = next(get_db())

levels = load_benchmark_levels(db)
print('TRI data for used benchmarks:')
for bench, dates in sorted(levels.items()):
    dates_list = sorted(dates.keys())
    print(f'  {bench}: {len(dates_list)} levels, first={dates_list[0]}, last={dates_list[-1]}')

graph = get_benchmark_graph(db)
print('Graph summary:')
for k, v in graph['summary'].items():
    print(f'  {k}: {v}')

print('Cluster details:')
for cluster in graph['clusters']:
    folios = cluster['folios']
    perf_counts = {}
    for f in folios:
        perf_counts[f['performance']] = perf_counts.get(f['performance'], 0) + 1
    print(f'  {cluster["name"]}: {len(folios)} folios, perf={perf_counts}')
    for f in folios[:2]:
        print(f'    folio={f["folio_number"]} client={f["client_name"]} scheme={f["scheme_name"]} bench={f["benchmark_name"]} perf={f["performance"]} xirr={f["xirr"]} bench_ret={f["benchmark_return"]} diff={f["benchmark_difference"]} note={f["benchmark_comparison_note"]}')