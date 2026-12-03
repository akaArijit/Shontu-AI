from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_graph import get_benchmark_graph

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    # Count data_not_available folios
    data_not_available = 0
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'data_not_available':
                data_not_available += 1
    
    # Get reconciliation
    rec = graph['reconciliation']
    
    print(f'Total folios: {rec["total_folios"]}')
    print(f'Unmapped: {rec["folios_unmapped"]}')
    print(f'No Valuation: {rec["folios_no_valuation"]}')
    print(f'Insufficient History: {rec["folios_insufficient_history"]}')
    print(f'Data Not Available: {rec["folios_data_not_available"]}')
    print(f'Ahead: {rec["folios_ahead"]}')
    print(f'Behind: {rec["folios_behind"]}')
    print(f'In Line: {rec["folios_in_line"]}')
    print(f'Reconciles: {rec["reconciles"]}')
    print(f'\nData Not Available folios: {data_not_available}')
finally:
    db.close()