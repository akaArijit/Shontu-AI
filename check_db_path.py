import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.core.paths import DATABASE_PATH
from mfd_dashboard.core.settings import DATABASE_URL
from mfd_dashboard.db.session import engine

print("=== Database Configuration ===")
print(f"DATABASE_PATH: {DATABASE_PATH}")
print(f"DATABASE_URL: {DATABASE_URL}")
print(f"Engine URL: {engine.url}")
print(f"Engine pool: {engine.pool}")
print(f"Engine pool class: {engine.pool.__class__.__name__}")

# Check if the file exists
import os
print(f"\nFile exists: {os.path.exists(DATABASE_PATH)}")
print(f"File size: {os.path.getsize(DATABASE_PATH) if os.path.exists(DATABASE_PATH) else 'N/A'}")

# Check the actual database connection
from mfd_dashboard.db.session import SessionLocal
from sqlalchemy import text
db = SessionLocal()
try:
    # Check which database file is being used
    result = db.execute(text("PRAGMA database_list")).fetchall()
    print(f"\nDatabase list: {result}")
    
    # Check the benchmark_levels table
    result = db.execute(text("SELECT COUNT(*) FROM benchmark_levels")).fetchone()
    print(f"benchmark_levels count: {result[0]}")
    
    # Check distinct keys
    result = db.execute(text("SELECT DISTINCT benchmark_name_key FROM benchmark_levels ORDER BY benchmark_name_key")).fetchall()
    print(f"Distinct keys: {len(result)}")
    for r in result[:5]:
        print(f"  {r[0]}")
finally:
    db.close()