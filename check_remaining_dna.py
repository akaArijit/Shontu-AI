from mfd_dashboard.db.session import get_db
from mfd_dashboard.client_benchmark import get_client_benchmark_comparison
from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from datetime import date, timedelta

db = next(get_db())
graph = get_benchmark_graph(db)
client_comp = get_client_benchmark_comparison(db)
levels = load_benchmark_levels(db)

# Find Data Not Available folios per benchmark
not_available_by_benchmark = {}
for cluster in graph['clusters']:
    bench_name = cluster['name']
    for folio in cluster['folios']:
        if folio['performance'] == 'not_available':
            if bench_name not in not_available_by_benchmark:
                not_available_by_benchmark[bench_name] = []
            not_available_by_benchmark[bench_name].append(folio)

print("=== REMAINING DATA NOT AVAILABLE ===")
for bench, folios in sorted(not_available_by_benchmark.items()):
    print(f"\n{bench}: {len(folios)} folios")
    tri_dates = levels.get(bench.lower(), {})
    if tri_dates:
        sorted_dates = sorted(tri_dates.keys())
        print(f"  TRI dates: {len(sorted_dates)} levels, first={sorted_dates[0]}, last={sorted_dates[-1]}")
    else:
        print(f"  TRI dates: NO DATA FOUND")
    
    for f in folios:
        client_id = f['client_id']
        # Find client
        for client in client_comp['clients']:
            if client['client_id'] == client_id:
                print(f"  Client {client['client_name']}: holding_days={client['avg_holding_days']}, cagr={client['cagr']}")
                if client['avg_holding_days']:
                    from_date = date.today() - timedelta(days=client['avg_holding_days'])
                    print(f"    Needs TRI from: {from_date}")
                print(f"    comparison_note: {client.get('comparison_note')}")
                break