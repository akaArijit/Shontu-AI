from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Scheme, Transaction, PortfolioValuation
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from mfd_dashboard.benchmark_coverage import load_benchmark_levels
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.calculations import classify_transaction
from datetime import date, timedelta

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    # Find folios for ICICI Pru Balanced Advantage Fund Reg (G)
    folios = db.query(Folio).join(Scheme).filter(Scheme.name.like('%ICICI Pru Balanced Advantage Fund Reg%')).all()
    for f in folios:
        print(f"Folio: {repr(f.folio_number)} | Client: {f.client.name if f.client else 'None'} | AUM: {f.aum}")
        
        transactions = db.query(Transaction).filter(Transaction.folio_id == f.id).all()
        print(f"  Transactions: {len(transactions)}")
        for t in transactions:
            print(f"    {t.transaction_date} | {t.transaction_type:15} | Raw: {t.transaction_type_raw:30} | Amount: {t.amount:>15} | Units: {t.units} | NAV: {t.nav}")
        
        valuation = db.query(PortfolioValuation).filter(PortfolioValuation.client_id == f.client_id).first()
        if valuation:
            print(f"  avg_holding_days: {valuation.avg_holding_days}")
            print(f"  cagr: {valuation.cagr}")
            print(f"  current_value: {valuation.current_value}")
            print(f"  purchase_value: {valuation.purchase_value}")
        
        # Check graph data
        for cluster in graph['clusters']:
            for gf in cluster['folios']:
                if gf['folio_number'] == f.folio_number:
                    print(f"  Graph: performance={gf['performance']}, holding_period={gf.get('holding_period')} days")
                    break
        
        # Check benchmark
        scheme = f.scheme
        if scheme and scheme.benchmark:
            bm_name = scheme.benchmark.benchmark_name
            print(f"  Benchmark: {bm_name}")
            
            levels = load_benchmark_levels(db)
            bm_key = normalize_header(bm_name)
            bm_levels = levels.get(bm_key, {})
            if bm_levels:
                dates = sorted(bm_levels.keys())
                print(f"  TRI range: {dates[0]} to {dates[-1]} ({len(dates)} levels)")
            else:
                print(f"  TRI: NO DATA")
        
        print()

finally:
    db.close()