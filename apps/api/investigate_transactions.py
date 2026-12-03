from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, Transaction, Scheme, Client
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from datetime import date, timedelta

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
    
    # Select 20 representative folios from different schemes
    target_schemes = [
        'UTI Flexi Cap Fund Reg (G)',
        'UTI Large Cap Fund Reg (G)', 
        'UTI Aggressive Hybrid Fund IDCW',
        'UTI Large & Mid cap Fund (G)',
        'UTI Aggressive Hybrid Fund (G)',
        'UTI Balanced Advantage Fund Reg (G)',
        'Mahindra Manulife Multi Cap Fund Reg (G)',
        'Nippon India Large Cap Fund (G)',
        'UTI Multi Asset Allocation Fund Reg (G)',
        'UTI Quant Fund Reg (G)',
    ]
    
    sampled = []
    for scheme_name in target_schemes:
        for folio_data in insufficient_folios:
            if folio_data['scheme_name'] == scheme_name and len(sampled) < 20:
                sampled.append(folio_data)
                break
    
    # If not enough, add more
    if len(sampled) < 20:
        for folio_data in insufficient_folios:
            if len(sampled) >= 20:
                break
            if folio_data not in sampled:
                sampled.append(folio_data)
    
    print(f"\n=== SAMPLING {len(sampled)} FOLIOS ===\n")
    
    for folio_data in sampled:
        folio_id = folio_data['folio_id'] if 'folio_id' in folio_data else None
        # Get full folio from DB
        folio = db.query(Folio).filter(Folio.folio_number == folio_data['folio_number']).first()
        if not folio:
            print(f"Folio {folio_data['folio_number']} not found in DB")
            continue
        
        # Get transactions
        transactions = db.query(Transaction).filter(Transaction.folio_id == folio.id).all()
        
        print(f"\n{'='*80}")
        print(f"FOLIO: {folio.folio_number}")
        print(f"  Client: {folio.client.name if folio.client else 'None'}")
        print(f"  Scheme: {folio.scheme.name if folio.scheme else 'None'}")
        print(f"  Benchmark: {folio_data['benchmark_name']}")
        print(f"  AUM: {folio.aum}")
        print(f"  Holding Period: {folio_data.get('holding_period')} days")
        print(f"  Transactions in DB: {len(transactions)}")
        
        if transactions:
            types = [t.transaction_type for t in transactions]
            print(f"  Transaction Types: {types}")
            dates = [t.date for t in transactions if t.date]
            if dates:
                print(f"  First Transaction: {min(dates)}")
                print(f"  Last Transaction: {max(dates)}")
            
            # Check for buy/sip/purchase/switch_in
            buy_types = {'buy', 'sip', 'purchase', 'switch_in'}
            has_buy = any(t in buy_types for t in types)
            print(f"  Has Buy/SIP/Purchase/Switch-in: {has_buy}")
            
            # Show first 5 transactions
            for t in transactions[:5]:
                print(f"    {t.date} | {t.transaction_type:15} | Amount: {t.amount} | Units: {t.units}")
        else:
            print(f"  NO TRANSACTIONS IN DATABASE")
        
        print()

finally:
    db.close()