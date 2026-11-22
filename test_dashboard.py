import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.dashboard import get_dashboard
from mfd_dashboard.db.session import SessionLocal

db = SessionLocal()
try:
    result = get_dashboard(db)
    print('Keys in result:', list(result.keys()))
    if 'folios' in result:
        folios = result['folios']
        print('Total folios:', len(folios))
        real_ones = [f for f in folios if f.get('comparison_type') == 'real_comparison' and f.get('benchmark_name') == 'Nifty Midcap 150 TRI']
        print('Real comparisons (Nifty Midcap 150 TRI):', len(real_ones))
        if real_ones:
            f = real_ones[0]
            print('  Status:', f.get('benchmark_comparison_status'))
            print('  Benchmark return:', f.get('benchmark_return'))
            print('  Folio comparison return:', f.get('folio_comparison_return'))
            print('  Benchmark difference:', f.get('benchmark_difference'))
        else:
            print('No real comparisons found')
    else:
        print('Error:', result.get('detail'))
finally:
    db.close()