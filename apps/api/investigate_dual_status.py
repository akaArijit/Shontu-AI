from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction, Scheme, PortfolioValuation, Client
from mfd_dashboard.benchmark_graph import get_benchmark_graph, _classify_folio, _folio_node
from mfd_dashboard.benchmark_coverage import load_benchmark_levels
from mfd_dashboard.ingest.values import normalize_header
from datetime import date, timedelta

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    folio_num = "'1001556411"
    
    # Get the folio from DB
    folio = db.query(Folio).filter(Folio.folio_number == folio_num).first()
    if not folio:
        print("FOLIO NOT FOUND")
    else:
        print(f"FOLIO: {folio.folio_number}")
        print(f"Client: {folio.client.name if folio.client else None}")
        print(f"Scheme: {folio.scheme.name if folio.scheme else None}")
        print(f"AUM: {folio.aum}")
        print(f"Units: {folio.units}")
        
        # Get transactions
        transactions = db.query(Transaction).filter(Transaction.folio_id == folio.id).all()
        print(f"\nTransactions ({len(transactions)}):")
        for t in transactions:
            print(f"  {t.transaction_date} | {t.transaction_type} | Raw: {t.transaction_type_raw} | Amount: {t.amount} | Units: {t.units} | NAV: {t.nav}")
        
        # Get valuation
        valuation = db.query(PortfolioValuation).filter(PortfolioValuation.client_id == folio.client_id).first()
        if valuation:
            print(f"\nValuation:")
            print(f"  avg_holding_days: {valuation.avg_holding_days}")
            print(f"  cagr: {valuation.cagr}")
            print(f"  current_value: {valuation.current_value}")
            print(f"  purchase_value: {valuation.purchase_value}")
        
        # Get benchmark
        scheme = folio.scheme
        if scheme and scheme.benchmark:
            bm_name = scheme.benchmark.benchmark_name
            print(f"\nBenchmark: {bm_name}")
            
            levels = load_benchmark_levels(db)
            bm_key = normalize_header(bm_name)
            bm_levels = levels.get(bm_key, {})
            if bm_levels:
                dates = sorted(bm_levels.keys())
                print(f"  TRI range: {dates[0]} to {dates[-1]} ({len(dates)} levels)")
            else:
                print(f"  TRI: NO DATA")
        
        # Now trace the classification through _classify_folio
        print(f"\n=== CLASSIFICATION TRACE ===")
        from mfd_dashboard.calculations import classify_transaction
        
        # Check each transaction classification
        for t in transactions:
            classified = classify_transaction(
                t.transaction_type_raw,
                description=t.description or "",
                source_scheme_name=t.source_scheme_name or "",
                target_scheme_name=t.target_scheme_name or ""
            )
            print(f"  {t.transaction_date} | Raw: '{t.transaction_type_raw}' -> Classified: '{classified}' | DB: '{t.transaction_type}'")
        
        # Now run _classify_folio directly
        print(f"\n=== RUNNING _classify_folio ===")
        benchmark_levels = load_benchmark_levels(db)
        valuation_date = date.today()
        status, benchmark_return, benchmark_difference, comparison_note, comparison_method = _classify_folio(
            folio, valuation, benchmark_levels, valuation_date
        )
        print(f"  Status: {status}")
        print(f"  Benchmark return: {benchmark_return}")
        print(f"  Benchmark difference: {benchmark_difference}")
        print(f"  Comparison note: {comparison_note}")
        print(f"  Comparison method: {comparison_method}")
        
        # Check which clusters it appears in
        print(f"\n=== CLUSTER MEMBERSHIP ===")
        for cluster in graph['clusters']:
            for f in cluster['folios']:
                if f['folio_number'] == "'1001556411":
                    print(f"  Cluster: {cluster['name']}")
                    print(f"    Performance: {f['performance']}")
                    print(f"    Holding period: {f.get('holding_period')} days")
                    print(f"    Comparison note: {f.get('comparison_note')}")
                    print(f"    Benchmark: {f.get('benchmark_name')}")
                    print(f"    Client: {f.get('client_name')}")
        
        # Check _folio_node output
        print(f"\n=== FOLIO NODE ===")
        node = _folio_node(folio, valuation, load_benchmark_levels(db), date.today())
        print(f"  Performance: {node.get('performance')}")
        print(f"  Holding period: {node.get('holding_period')}")
        print(f"  Comparison note: {node.get('comparison_note')}")
        print(f"  Benchmark return: {node.get('benchmark_return')}")
        print(f"  Benchmark difference: {node.get('benchmark_difference')}")
        print(f"  Comparison method: {node.get('comparison_method')}")

finally:
    db.close()