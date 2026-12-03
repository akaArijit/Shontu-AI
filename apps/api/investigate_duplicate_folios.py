from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Scheme, Transaction, PortfolioValuation, Client
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from sqlalchemy import func
from collections import defaultdict

db = SessionLocal()
try:
    print("=== DUPLICATE FOLIO NUMBERS PER CLIENT ===\n")
    
    # Find all folio numbers that appear more than once for the same client
    duplicates = db.query(
        Folio.folio_number,
        Folio.client_id,
        func.count(Folio.id).label('count')
    ).group_by(
        Folio.folio_number,
        Folio.client_id
    ).having(func.count(Folio.id) > 1).all()
    
    print(f"Total duplicate (client, folio_number) combinations: {len(duplicates)}")
    print()
    
    total_duplicate_folios = 0
    for dup in duplicates:
        folio_num, client_id, count = dup.folio_number, dup.client_id, dup.count
        total_duplicate_folios += count
        
        client = db.query(Client).filter(Client.id == client_id).first()
        client_name = client.name if client else f"Unknown (ID: {client_id})"
        
        print(f"Client: {client_name} | Folio: {folio_num} | Count: {count}")
        
        # Get all folios with this number for this client
        folios = db.query(Folio).filter(
            Folio.folio_number == folio_num,
            Folio.client_id == client_id
        ).all()
        
        for f in folios:
            scheme_name = f.scheme.name if f.scheme else "None"
            benchmark = f.scheme.benchmark.benchmark_name if f.scheme and f.scheme.benchmark else "None"
            aum = f.aum
            
            # Transaction count
            txn_count = db.query(func.count(Transaction.id)).filter(Transaction.folio_id == f.id).scalar()
            
            # Valuation
            valuation = db.query(PortfolioValuation).filter(PortfolioValuation.client_id == client_id).first()
            hp = valuation.avg_holding_days if valuation else None
            
            # Classification from graph
            classification = "unknown"
            from mfd_dashboard.benchmark_graph import get_benchmark_graph
            graph = get_benchmark_graph(db)
            for cluster in graph['clusters']:
                for gf in cluster['folios']:
                    if gf['folio_number'] == f.folio_number:
                        classification = gf.get('performance')
                        break
            
            print(f"  Folio ID: {f.id} | Scheme: {scheme_name} | Benchmark: {benchmark} | AUM: {aum} | Txns: {txn_count} | HP: {hp}d | Class: {classification}")
        
        print()
    
    print(f"Total folios involved in duplicates: {total_duplicate_folios}")
    
    # Now check same folio number across DIFFERENT clients
    print("\n=== SAME FOLIO NUMBER ACROSS DIFFERENT CLIENTS ===\n")
    
    cross_client_duplicates = db.query(
        Folio.folio_number,
        func.count(func.distinct(Folio.client_id)).label('client_count'),
        func.count(Folio.id).label('total_folios')
    ).group_by(Folio.folio_number).having(func.count(func.distinct(Folio.client_id)) > 1).all()
    
    print(f"Folio numbers used by multiple clients: {len(cross_client_duplicates)}")
    for dup in cross_client_duplicates:
        print(f"  Folio: {dup.folio_number} | Clients: {dup.client_count} | Total folios: {dup.total_folios}")
    
    # Now analyze the specific case of '1001556411'
    print("\n=== DETAILED ANALYSIS: '1001556411' ===\n")
    
    folios_100155 = db.query(Folio).filter(Folio.folio_number == "'1001556411").all()
    for f in folios_100155:
        print(f"Folio ID: {f.id}")
        print(f"  Client: {f.client.name if f.client else 'None'} (ID: {f.client_id})")
        print(f"  Scheme: {f.scheme.name if f.scheme else 'None'}")
        print(f"  Benchmark: {f.scheme.benchmark.benchmark_name if f.scheme and f.scheme.benchmark else 'None'}")
        print(f"  AUM: {f.aum}")
        print(f"  Units: {f.units}")
        print(f"  Value Date: {f.value_date}")
        print(f"  Match Status: {f.match_status}")
        print(f"  Match Note: {f.match_note}")
        print(f"  Source Row: {f.source_row}")
        print(f"  Dedupe Key: {f.dedupe_key}")
        
        # Transactions
        txns = db.query(Transaction).filter(Transaction.folio_id == f.id).all()
        print(f"  Transactions: {len(txns)}")
        for t in txns:
            print(f"    {t.transaction_date} | {t.transaction_type} | {t.transaction_type_raw} | {t.amount} | {t.units}")
        
        # Valuation
        val = db.query(PortfolioValuation).filter(PortfolioValuation.client_id == f.client_id).first()
        if val:
            print(f"  Holding Period: {val.avg_holding_days}d | CAGR: {val.cagr}%")
        
        print()

finally:
    db.close()