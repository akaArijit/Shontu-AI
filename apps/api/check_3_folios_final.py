from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction, Scheme, PortfolioValuation
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.benchmark_coverage import load_benchmark_levels
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.calculations import classify_transaction

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    folio_numbers = ["'24967331/49", "'24967376/11", "'1001556411"]
    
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
        for t in db.query(Transaction).filter(Transaction.folio_id == folio.id).all():
            classified = classify_transaction(
                t.transaction_type_raw,
                description=t.description or "",
                source_scheme_name=t.source_scheme_name or "",
                target_scheme_name=t.target_scheme_name or ""
            )
            print(f"    {t.transaction_date} | Raw: '{t.transaction_type_raw}' | Classified: '{classified}' | DB: '{t.transaction_type}'")
        
        # Check why insufficient_history
        print(f"\n  Why Insufficient History?")
        from mfd_dashboard.calculations import classify_transaction
        hp = None
        for cluster in graph['clusters']:
            for f in cluster['folios']:
                if f['folio_number'] == folio_num:
                    hp = f.get('holding_period')
                    break
        
        if hp:
            print(f"  Holding period: {hp} days")
            # Check if TRI covers holding period
            scheme = folio.scheme
            if scheme and scheme.benchmark:
                bm_name = scheme.benchmark.benchmark_name
                levels = load_benchmark_levels(db)
                bm_key = normalize_header(bm_name)
                bm_levels = levels.get(bm_key, {})
                if bm_levels:
                    dates = sorted(bm_levels.keys())
                    earliest_tri = dates[0]
                    latest_tri = dates[-1]
                    valuation_date = date.today()
                    folio_start = valuation_date - timedelta(days=hp)
                    comparison_start = min(valuation_date, latest_tri) - timedelta(days=hp)
                    
                    print(f"  TRI range: {earliest_tri} to {latest_tri}")
                    print(f"  Valuation date: {valuation_date}")
                    print(f"  Folio start: {folio_start}")
                    print(f"  Comparison start needed: {comparison_start}")
                    print(f"  TRI covers holding period: {earliest_tri <= comparison_start and latest_tri >= min(valuation_date, latest_tri)}")
        
        # Check if SIP is enough for classification
        print(f"\n  Transaction Classification Check:")
        from mfd_dashboard.calculations import classify_transaction
        for t in db.query(Transaction).filter(Transaction.folio_id == folio.id).all():
            is_buy = t.transaction_type in ('purchase', 'sip', 'switch_in', 'buy')
            print(f"  {t.transaction_date} | {t.transaction_type} | is_buy={is_buy}")
        
        print()

finally:
    db.close()