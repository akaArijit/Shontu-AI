from mfd_dashboard.db.session import get_db
from mfd_dashboard.benchmark_data import load_benchmark_levels
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.client_benchmark import get_client_benchmark_comparison
from mfd_dashboard.benchmark_mappings import list_benchmark_mappings
from datetime import date, timedelta

db = next(get_db())

# Get the Graph data
graph = get_benchmark_graph(db)

# Get client comparison data
client_comp = get_client_benchmark_comparison(db)

# Get TRI levels
levels = load_benchmark_levels(db)

# Get mappings
mappings = list_benchmark_mappings(db)

# Find Data Not Available folios per benchmark
not_available_by_benchmark = {}
for cluster in graph['clusters']:
    bench_name = cluster['name']
    for folio in cluster['folios']:
        if folio['performance'] == 'not_available':
            if bench_name not in not_available_by_benchmark:
                not_available_by_benchmark[bench_name] = []
            not_available_by_benchmark[bench_name].append(folio)

print("=== DATA NOT AVAILABLE BENCHMARKS ===")
for bench, folios in sorted(not_available_by_benchmark.items()):
    print(f"\n{bench}: {len(folios)} folios")
    # Get earliest folio transaction date from client comparison
    client_ids = [f['client_id'] for f in folios]
    
    # Check TRI data for this benchmark
    key = bench.lower().replace(' ', '').replace('&', '').replace('+', '')
    # Find matching key in levels
    tri_dates = levels.get(bench.lower(), {})
    if not tri_dates:
        # Try normalized key
        for k, v in levels.items():
            if k.replace(' ', '').replace('-', '').replace('&', '').replace('+', '') == bench.lower().replace(' ', '').replace('-', '').replace('&', '').replace('+', ''):
                tri_dates = v
                break
    
    if tri_dates:
        sorted_dates = sorted(tri_dates.keys())
        print(f"  TRI dates: {len(sorted_dates)} levels, first={sorted_dates[0]}, last={sorted_dates[-1]}")
    else:
        print(f"  TRI dates: NO DATA FOUND")
    
    # Check client comparison for holding periods
    for client in client_comp['clients']:
        if client['client_id'] in client_ids and client['benchmark_name'] == bench:
            print(f"  Client {client['client_name']}: holding_days={client['avg_holding_days']}, cagr={client['cagr']}, abs_ret={client['absolute_return']}")
            if client['avg_holding_days']:
                from_date = date.today() - timedelta(days=client['avg_holding_days'])
                print(f"    Needs TRI from: {from_date}")

# Also check which benchmarks are used by reviewed mappings
print("\n=== BENCHMARKS USED BY REVIEWED MAPPINGS ===")
mapping_data = mappings
for item in mapping_data['mappings']:
    if item['review_status'] == 'reviewed' and item['benchmark_name'] != 'Other / Unmapped':
        print(f"  {item['benchmark_name']}: {item['folio_count']} folios, {item['scheme_name']}")