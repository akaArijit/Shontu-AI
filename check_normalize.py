import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.ingest.values import normalize_header

test_names = [
    'Nifty 500 TRI',
    'Nifty Midcap 150 TRI',
    'Nifty 50 TRI',
    'CRISIL Hybrid 35+65',
    'Nifty 500 TRI',
    'nifty 500 tri',
]

for name in test_names:
    print('{} -> {}'.format(name, normalize_header(name)))