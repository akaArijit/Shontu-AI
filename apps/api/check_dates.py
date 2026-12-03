from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.benchmark_graph import get_benchmark_graph
from datetime import date, timedelta

db = SessionLocal()
try:
    graph = get_benchmark_graph(db)
    
    # Find the earliest date needed for data_not_available folios
    earliest_date = date.today()
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'data_not_available':
                holding_days = folio.get('holding_period')
                if holding_days:
                    needed_date = date.today() - timedelta(days=holding_days)
                    if needed_date < earliest_date:
                        earliest_date = needed_date
                        print(f'Earliest so far: {needed_date} from {folio["scheme_name"]} holding {holding_days}d')
    
    print(f'\nEarliest date needed for ANY of the 75 folios: {earliest_date}')
    print(f'That is {earliest_date.year - 2016} years before 2016')
    
    # Also check each benchmark's earliest
    print('\nPer-benchmark earliest dates:')
    benchmark_earliest = {}
    for cluster in graph['clusters']:
        for folio in cluster['folios']:
            if folio['performance'] == 'data_not_available':
                bm = folio['benchmark_name']
                holding_days = folio.get('holding_period')
                if holding_days:
                    needed_date = date.today() - timedelta(days=holding_days)
                    if bm not in benchmark_earliest or needed_date < benchmark_earliest[bm]:
                        benchmark_earliest[bm] = needed_date
    
    for bm, d in sorted(benchmark_earliest.items()):
        print(f'  {bm}: {d}')
finally:
    db.close()