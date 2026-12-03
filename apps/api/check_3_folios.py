from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction, Scheme, PortfolioValuation, Client
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.benchmark_coverage import load_benchmark_levels
from mfd_dashboard.ingest.values import normalize_header
from datetime import date, timedelta

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    folio_numbers = ['24967331/49', '24967376/11', '1001556411']
    
    for folio_num in folio_numbers:
        print(f"\n{'='*80}")
        print(f"FOLIO: {folio_num}")
        print(f"{'='*80}")
        
        # Get folio from DB
        folio = db.query(Folio).filter(Folio.folio_number == folio_num).first()
        if not folio:
            print(f"  NOT FOUND IN DB")
            continue
        
        print(f"  Client: {folio.client.name if folio.client else 'None'}")
        print(f"  Scheme: {folio.scheme.name if folio.scheme else 'None'}")
        print(f"  AUM: {folio.aum}")
        print(f"  Units: {folio.units}")
        
        # Get transactions
        transactions = db.query(Transaction).filter(Transaction.folio_id == folio.id).all()
        print(f"\n  Transactions ({len(transactions)}):")
        for t in transactions:
            print(f"    {t.transaction_date} | {t.transaction_type:15} | Raw: {t.transaction_type_raw:30} | Amount: {t.amount:>15} | Units: {t.units} | NAV: {t.nav} | Source Row: {t.source_row}")
        
        # Get valuation
        valuation = db.query(PortfolioValuation).filter(PortfolioValuation.client_id == folio.client_id).first()
        if valuation:
            print(f"\n  Valuation:")
            print(f"    avg_holding_days: {valuation.avg_holding_days}")
            print(f"    cagr: {valuation.cagr}")
            print(f"    current_value: {valuation.current_value}")
            print(f"    purchase_value: {valuation.purchase_value}")
        
        # Get benchmark info
        scheme = folio.scheme
        if scheme and scheme.benchmark:
            bm_name = scheme.benchmark.benchmark_name
            print(f"\n  Benchmark: {bm_name}")
            
            # Get TRI data
            levels = load_benchmark_levels(db)
            bm_key = normalize_header(bm_name)
            bm_levels = levels.get(bm_key, {})
            if bm_levels:
                dates = sorted(bm_levels.keys())
                print(f"    TRI range: {dates[0]} to {dates[-1]} ({len(dates)} levels)")
            else:
                print(f"    TRI: NO DATA")
        
        # Get holding period from graph
        for cluster in graph['clusters']:
            for f in cluster['folios']:
                if f['folio_number'] == folio_num:
                    print(f"\n  Graph Data:")
                    print(f"    performance: {f['performance']}")
                    print(f"    holding_period: {f.get('holding_period')} days")
                    print(f"    comparison_note: {f.get('comparison_note')}")
                    break
        
        # Check classification logic
        print(f"\n  Classification Analysis:")
        from mfd_dashboard.calculations import classify_transaction
        for t in transactions:
            classified = classify_transaction(
                t.transaction_type_raw,
                description=t.description or "",
                source_scheme_name=t.source_scheme_name or "",
                target_scheme_name=t.target_scheme_name or ""
            )
            print(f"    {t.transaction_date} | Raw: '{t.transaction_type_raw}' | Classified: '{classified}' | DB: '{t.transaction_type}'")
        
        print()

finally:
    db.close()