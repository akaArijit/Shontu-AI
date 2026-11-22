import sys
sys.path.insert(0, 'apps/api/src')
import sqlite3
from mfd_dashboard.ingest.values import normalize_header

conn = sqlite3.connect('data/local/mfd.sqlite3')
cursor = conn.cursor()

problematic = [
    'CRISIL Hybrid 35+65',
    'BSE 200 TRI',
    'Nifty 50 Value 20 TRI',
    'CRISIL Liquid Fund Index',
    'CRISIL Short Term Bond Index',
    'Nifty Consumption TRI',
]

for bm in problematic:
    cursor.execute('SELECT DISTINCT benchmark_name_key FROM benchmark_levels WHERE benchmark_name = ?', (bm,))
    result = cursor.fetchone()
    if result:
        print('  "{}" -> stored key: "{}"'.format(bm, result[0]))
    else:
        norm = normalize_header(bm)
        cursor.execute('SELECT DISTINCT benchmark_name_key FROM benchmark_levels WHERE benchmark_name_key = ?', (norm,))
        result = cursor.fetchone()
        if result:
            print('  "{}" -> normalized "{}" found as key: "{}"'.format(bm, norm, result[0]))
        else:
            print('  "{}" -> NOT FOUND in database'.format(bm))

conn.close()