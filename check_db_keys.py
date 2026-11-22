import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    # Check the actual stored benchmark_name_key values for problematic benchmarks
    result = db.execute(text("""
        SELECT DISTINCT benchmark_name_key, benchmark_name 
        FROM benchmark_levels 
        WHERE benchmark_name_key LIKE '%crisil%' 
           OR benchmark_name_key LIKE '%bse 200%'
           OR benchmark_name_key LIKE '%nifty 50 value 20%'
           OR benchmark_name_key LIKE '%crisil liquid%'
           OR benchmark_name_key LIKE '%crisil short%'
           OR benchmark_name_key LIKE '%nifty 50 arbitrage%'
           OR benchmark_name_key LIKE '%nifty 50 value 20%'
           OR benchmark_name_key LIKE '%nifty manufacturing%'
           OR benchmark_name_key LIKE '%nifty psu%'
        ORDER BY benchmark_name_key
    """))
    for row in db.execute(text("""
        SELECT DISTINCT benchmark_name_key, benchmark_name 
        FROM benchmark_levels 
        WHERE benchmark_name_key LIKE '%crisil%' 
           OR benchmark_name_key LIKE '%bse 200%'
           OR benchmark_name_key LIKE '%nifty 50 value 20%'
           OR benchmark_name_key LIKE '%crisil liquid%'
           OR benchmark_name_key LIKE '%crisil short%'
           OR benchmark_name_key LIKE '%nifty 50 arbitrage%'
           OR benchmark_name_key LIKE '%nifty 50 value 20%'
           OR benchmark_name_key LIKE '%nifty manufacturing%'
           OR benchmark_name_key LIKE '%nifty psu%'
        ORDER BY benchmark_name_key
    """)).fetchall():
        print(f'Key: {row[0]!r}, Name: {row[1]!r}')
finally:
    db.close()