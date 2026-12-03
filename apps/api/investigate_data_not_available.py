from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.benchmark_coverage import load_benchmark_levels
from mfd_dashboard.db.models import BenchmarkLevel, Scheme
from sqlalchemy import func
import json

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    # Collect all data_not_available folios
    data_not_available_folios = []
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'data_not_available':
                data_not_available_folios.append({
                    'cluster': cluster['name'],
                    'scheme_name': folio['scheme_name'],
                    'benchmark_name': folio['benchmark_name'],
                    'folio_number': folio['folio_number'],
                    'client_name': folio['client_name'],
                    'comparison_note': folio.get('comparison_note', 'N/A'),
                    'aum': folio.get('aum'),
                    'holding_days': folio.get('holding_period')
                })
    
    print(f"Total data_not_available folios: {len(data_not_available_folios)}")
    print()
    
    # Group by benchmark
    by_benchmark = {}
    for f in data_not_available_folios:
        bm = f['benchmark_name']
        if bm not in by_benchmark:
            by_benchmark[bm] = []
        by_benchmark[bm].append(f)
    
    print("BREAKDOWN BY BENCHMARK:")
    for bm, folios in sorted(by_benchmark.items(), key=lambda x: -len(x[1])):
        print(f"\n  Benchmark: {bm} ({len(folios)} folios)")
        for f in folios:
            print(f"    - {f['scheme_name']} | Folio: {f['folio_number']} | Client: {f['client_name']} | Note: {f['comparison_note']} | Holding: {f['holding_days']}d | AUM: {f['aum']}")
    
    # Now check TRI data for each benchmark
    print("\n\nTRI DATA CHECK:")
    levels = load_benchmark_levels(db)
    for bm in by_benchmark.keys():
        normalized = bm.lower().replace(' ', '_').replace('-', '_').replace('&', 'and')
        bm_levels = levels.get(normalized, {})
        if bm_levels:
            dates = sorted(bm_levels.keys())
            print(f"  {bm}: {len(bm_levels)} levels, {dates[0]} to {dates[-1]}")
        else:
            print(f"  {bm}: NO TRI DATA")
    
    # Also check scheme->benchmark mappings for these schemes
    print("\n\nSCHEME MAPPINGS:")
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'data_not_available':
                scheme_name = folio['scheme_name']
                scheme = db.query(Scheme).filter(Scheme.name == scheme_name).first()
                if scheme and scheme.benchmark:
                    print(f"  {scheme_name} -> {scheme.benchmark.benchmark_name} (status: {scheme.benchmark.status})")
                else:
                    print(f"  {scheme_name} -> NO MAPPING")
    
finally:
    db.close()