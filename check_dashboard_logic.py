import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels, benchmark_level_summaries
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.dashboard import get_dashboard

db = SessionLocal()
try:
    # Check load_benchmark_levels
    levels = load_benchmark_levels(db)
    print('load_benchmark_levels: {} keys'.format(len(levels)))
    
    # Check benchmark_level_summaries
    summaries = benchmark_level_summaries(db)
    print('benchmark_level_summaries: {} summaries'.format(len(summaries)))
    
    # Check get_dashboard
    print('\nCalling get_dashboard...')
    dashboard = get_dashboard(db)
    print('Dashboard folios:', len(dashboard.get('folios', [])))
    
    # Check real_comparison folios
    real_comps = [f for f in dashboard.get('folios', []) if f.get('comparison_type') == 'real_comparison']
    print('Real comparison folios in dashboard:', len(real_comps))
    
    for f in real_comps[:3]:
        print('  Folio: {}'.format(f.get('folio_number')))
        print('    benchmark_name: {}'.format(f.get('benchmark_name')))
        print('    benchmark_comparison_status: {}'.format(f.get('benchmark_comparison_status')))
        print('    benchmark_return: {}'.format(f.get('benchmark_return')))
        print('    folio_comparison_return: {}'.format(f.get('folio_comparison_return')))
        print('    benchmark_difference: {}'.format(f.get('benchmark_difference')))
        print('    benchmark_comparison_method: {}'.format(f.get('benchmark_comparison_method')))
        print()
finally:
    db.close()