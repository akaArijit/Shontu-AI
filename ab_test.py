import sys
sys.path.insert(0, 'apps/api/src')

from mfd_dashboard.benchmark_data import load_benchmark_levels, benchmark_level_summaries
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.db.session import SessionLocal, engine
from mfd_dashboard.db.models import BenchmarkLevel
from mfd_dashboard.cache import get_benchmark_levels_cache, _benchmark_levels_cache, invalidate_benchmark_levels_cache
from sqlalchemy import select, func, text
from datetime import date, datetime
from decimal import Decimal

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def test_raw_query(session, label):
    print_section(f"RAW QUERY TEST: {label}")
    query = select(BenchmarkLevel).order_by(
        BenchmarkLevel.benchmark_name_key,
        BenchmarkLevel.level_date
    )
    rows = session.scalars(query).all()
    print(f"  Total rows returned: {len(rows)}")
    if rows:
        keys = set()
        dates = []
        for r in rows[:5]:
            keys.add(r.benchmark_name_key)
            dates.append(r.level_date)
            print(f"    {r.benchmark_name_key} | {r.level_date} | {r.level}")
        print(f"  Distinct benchmark_name_key: {len(keys)}")
        print(f"  First 5 keys: {sorted(list(keys))[:5]}")
        all_dates = [r.level_date for r in rows]
        print(f"  Min date: {min(all_dates)}, Max date: {max(all_dates)}")
    else:
        print("  NO ROWS RETURNED!")
    return rows

def test_load_benchmark_levels(session, label):
    print_section(f"load_benchmark_levels: {label}")
    # Check cache before
    cached = get_benchmark_levels_cache()
    print(f"  Cache before: {'HIT' if cached else 'MISS'} ({len(cached) if cached else 0} keys)")
    
    result = load_benchmark_levels(session)
    print(f"  Result: {len(result)} keys")
    if result:
        for k in sorted(result.keys())[:5]:
            print(f"    {k}: {len(result[k])} levels")
    else:
        print("  EMPTY RESULT!")
    
    # Check cache after
    cached = get_benchmark_levels_cache()
    print(f"  Cache after: {'HIT' if cached else 'MISS'} ({len(cached) if cached else 0} keys)")
    return result

def test_benchmark_level_summaries(session, label):
    print_section(f"benchmark_level_summaries: {label}")
    from mfd_dashboard.cache import get_benchmark_summaries_cache, _benchmark_summaries_cache
    cached = get_benchmark_summaries_cache()
    print(f"  Cache before: {'HIT' if cached else 'MISS'} ({len(cached) if cached else 0} summaries)")
    
    result = benchmark_level_summaries(session)
    print(f"  Result: {len(result)} summaries")
    if result:
        for r in result[:5]:
            print(f"    {r['benchmark_name']}: {r['level_count']} levels")
    else:
        print("  EMPTY RESULT!")
    
    cached = get_benchmark_summaries_cache()
    print(f"  Cache after: {'HIT' if cached else 'MISS'} ({len(cached) if cached else 0} summaries)")
    return result

# Clear cache
invalidate_benchmark_levels_cache()
print("Cache invalidated")

# STEP 2: Same-session A/B test
print_section("STEP 2: SAME-SESSION A/B TEST")

# Get a session like the API does
session = SessionLocal()

try:
    print("\n--- Testing with SAME session ---")
    
    # 1. Call benchmark_level_summaries
    test_benchmark_level_summaries(session, "A/B Test 1 - summaries")
    
    # 2. Immediately call load_benchmark_levels
    test_load_benchmark_levels(session, "A/B Test 1 - load_levels")
    
    # 3. Raw query
    test_raw_query(session, "A/B Test 1 - raw query")
    
finally:
    session.close()

# STEP 3: Raw query test
print_section("STEP 3: RAW QUERY TEST (new session)")
session2 = SessionLocal()
try:
    test_raw_query(session2, "Raw Query - Fresh Session")
finally:
    session2.close()

# STEP 4: Test cache behavior
print_section("STEP 4: CACHE BEHAVIOR TEST")
invalidate_benchmark_levels_cache()

session3 = SessionLocal()
try:
    # First call (cache miss)
    print("\n--- First call (cache miss) ---")
    test_load_benchmark_levels(session3, "Cache Test - First call")
    
    # Second call (cache hit)
    print("\n--- Second call (cache hit) ---")
    test_load_benchmark_levels(session3, "Cache Test - Second call")
    
    # Third call with fresh session (should hit cache)
    print("\n--- Third call with fresh session (should hit cache) ---")
    session4 = SessionLocal()
    try:
        test_load_benchmark_levels(session4, "Cache Test - Fresh session")
    finally:
        session4.close()
finally:
    session3.close()

# STEP 5: Fresh SessionLocal() inside API process
print_section("STEP 5: FRESH SESSIONLOCAL() INSIDE API PROCESS")
invalidate_benchmark_levels_cache()
session5 = SessionLocal()
try:
    test_load_benchmark_levels(session5, "Fresh SessionLocal inside API")
finally:
    session5.close()

# Check cache state
print_section("FINAL CACHE STATE")
print(f"_benchmark_levels_cache: {_benchmark_levels_cache}")
if _benchmark_levels_cache and isinstance(_benchmark_levels_cache.data, dict):
    print(f"  Keys: {len(_benchmark_levels_cache.data)}")

print_section("TEST COMPLETE")