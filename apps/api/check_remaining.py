from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_graph import get_benchmark_graph

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    # Collect remaining data_not_available folios
    remaining = []
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'data_not_available':
                remaining.append({
                    'scheme_name': folio['scheme_name'],
                    'benchmark_name': folio['benchmark_name'],
                    'folio_number': folio['folio_number'],
                    'client_name': folio['client_name'],
                    'comparison_note': folio.get('comparison_note', 'N/A'),
                    'holding_days': folio.get('holding_period')
                })
    
    print(f"Remaining Data Not Available folios: {len(remaining)}")
    print()
    
    # Group by benchmark
    by_benchmark = {}
    for f in remaining:
        bm = f['benchmark_name']
        if bm not in by_benchmark:
            by_benchmark[bm] = []
        by_benchmark[bm].append(f)
    
    print("BREAKDOWN BY BENCHMARK:")
    for bm, folios in sorted(by_benchmark.items(), key=lambda x: -len(x[1])):
        print(f"\n  Benchmark: {bm} ({len(folios)} folios)")
        for f in folios:
            print(f"    - {f['scheme_name']} | Folio: {f['folio_number']} | Client: {f['client_name']} | Note: {f['comparison_note']} | Holding: {f['holding_days']}d")
    
finally:
    db.close()