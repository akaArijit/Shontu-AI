from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from collections import Counter

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    # Collect all insufficient_history folios
    insufficient_folios = []
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'insufficient_history':
                insufficient_folios.append(folio)
    
    print(f"Total Insufficient History folios: {len(insufficient_folios)}")
    print()
    
    # 1. Break down by benchmark
    print("=== BREAKDOWN BY BENCHMARK ===")
    benchmark_counts = Counter(f['benchmark_name'] for f in insufficient_folios)
    for bm, count in benchmark_counts.most_common():
        print(f"  {bm}: {count}")
    print()
    
    # 2. Break down by scheme
    print("=== TOP 20 SCHEMES ===")
    scheme_counts = Counter(f['scheme_name'] for f in insufficient_folios)
    for scheme, count in scheme_counts.most_common(20):
        print(f"  {scheme}: {count}")
    print()
    
    # 3. Break down by folio value (AUM)
    print("=== FOLIO VALUE DISTRIBUTION ===")
    aum_ranges = {
        '0-10K': (0, 10000),
        '10K-50K': (10000, 50000),
        '50K-1L': (50000, 100000),
        '1L-5L': (100000, 500000),
        '5L-10L': (500000, 1000000),
        '10L-50L': (1000000, 5000000),
        '50L-1Cr': (5000000, 10000000),
        '1Cr+': (10000000, float('inf'))
    }
    aum_counts = {k: 0 for k in aum_ranges}
    for f in insufficient_folios:
        aum = f.get('aum') or 0
        for label, (lo, hi) in aum_ranges.items():
            if lo <= aum < hi:
                aum_counts[label] += 1
                break
    for label, count in aum_counts.items():
        print(f"  {label}: {count}")
    print()
    
    # 4. Break down by holding period
    print("=== HOLDING PERIOD DISTRIBUTION ===")
    hp_ranges = {
        '0-30d': (0, 30),
        '30-90d': (30, 90),
        '90-180d': (90, 180),
        '180-365d': (180, 365),
        '1-2y': (365, 730),
        '2-3y': (730, 1095),
        '3-5y': (1095, 1825),
        '5y+': (1825, float('inf'))
    }
    hp_counts = {k: 0 for k in hp_ranges}
    for f in insufficient_folios:
        hp = f.get('holding_period') or 0
        for label, (lo, hi) in hp_ranges.items():
            if lo <= hp < hi:
                hp_counts[label] += 1
                break
    for label, count in hp_counts.items():
        print(f"  {label}: {count}")
    print()
    
    # 5. Reasons for insufficient history
    print("=== REASONS FOR INSUFFICIENT HISTORY ===")
    reason_counts = Counter()
    for f in insufficient_folios:
        # We need to check the comparison_note or determine reason
        # The graph doesn't store the reason directly for insufficient_history
        # But we can infer from the data
        hp = f.get('holding_period')
        aum = f.get('aum')
        note = f.get('comparison_note', 'No note')
        reason_counts[note] += 1
    
    for reason, count in reason_counts.most_common():
        print(f"  {reason}: {count}")
    print()
    
    # 6. Check TRI coverage for each benchmark
    print("=== TRI HISTORY FOR EACH BENCHMARK ===")
    from mfd_dashboard.benchmark_coverage import load_benchmark_levels
    from mfd_dashboard.ingest.values import normalize_header
    
    levels = load_benchmark_levels(db)
    
    for bm in benchmark_counts.keys():
        key = normalize_header(bm)
        data = levels.get(key, {})
        if data:
            dates = sorted(data.keys())
            print(f"  {bm}: {len(data)} levels, {dates[0]} to {dates[-1]}")
        else:
            print(f"  {bm}: NO TRI DATA")
    print()
    
    # 7. For each folio, check if TRI covers holding period
    print("=== FOLIOS WHERE TRI COULD BE EXTENDED ===")
    from datetime import date, timedelta
    
    today = date.today()
    valuation_date = today  # approximate
    
    recoverable = 0
    need_earlier_tri = 0
    
    for f in insufficient_folios:
        hp = f.get('holding_period')
        bm = f['benchmark_name']
        bm_key = normalize_header(bm)
        bm_levels = levels.get(bm_key, {})
        
        if hp and bm_levels:
            bm_dates = sorted(bm_levels.keys())
            earliest_tri = bm_dates[0]
            latest_tri = bm_dates[-1]
            
            # Folio holding start date
            folio_start = valuation_date - timedelta(days=hp)
            
            # Check if TRI starts after folio start
            if earliest_tri > folio_start:
                need_earlier_tri += 1
            else:
                recoverable += 1
    
    print(f"  Could be recovered if TRI extended: {recoverable}")
    print(f"  Need earlier TRI start: {need_earlier_tri}")
    print(f"  Total analyzed: {recoverable + need_earlier_tri}")
    print()
    
    # 8. Detailed analysis for top schemes
    print("=== DETAILED: TOP 5 SCHEMES ===")
    for scheme, count in scheme_counts.most_common(5):
        print(f"\n  Scheme: {scheme} ({count} folios)")
        scheme_folios = [f for f in insufficient_folios if f['scheme_name'] == scheme]
        bm = scheme_folios[0]['benchmark_name']
        bm_key = normalize_header(bm)
        bm_levels = levels.get(bm_key, {})
        if bm_levels:
            dates = sorted(bm_levels.keys())
            print(f"    Benchmark: {bm}")
            print(f"    TRI range: {dates[0]} to {dates[-1]} ({len(dates)} levels)")
        for f in scheme_folios[:3]:
            hp = f.get('holding_period')
            aum = f.get('aum')
            note = f.get('comparison_note', 'No note')
            print(f"    Folio: {f['folio_number']} | HP: {hp}d | AUM: {aum} | Note: {note}")
    
finally:
    db.close()