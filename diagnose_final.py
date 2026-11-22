import sqlite3
import requests
import json

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 80)
print("1. TRANSACTION LINKAGE COUNTS")
print("=" * 80)

cursor.execute('SELECT COUNT(*) FROM transactions')
total_txns = cursor.fetchone()[0]
print(f"Total transactions: {total_txns}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE folio_id IS NOT NULL')
print(f"Transactions with folio_id NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NOT NULL')
print(f"Transactions with scheme_id NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_name IS NOT NULL')
print(f"Transactions with scheme_name NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM folios WHERE first_investment_date IS NOT NULL')
print(f"Folios with first_investment_date NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('''
    SELECT COUNT(DISTINCT f.id) 
    FROM folios f 
    JOIN transactions t ON t.folio_id = f.id
''')
print(f"Folios with at least one linked transaction: {cursor.fetchone()[0]}")

cursor.execute('SELECT match_status, COUNT(*) FROM transactions GROUP BY match_status')
print("\nUnmatched transactions by match_status:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

print("\n" + "=" * 80)
print("2. 10 UNMATCHED TRANSACTION EXAMPLES")
print("=" * 80)

cursor.execute('''
    SELECT 
        t.id,
        t.source_folio_number,
        t.normalized_folio_number,
        t.scheme_name,
        t.source_iwell_code,
        t.source_client_name,
        t.match_status,
        t.review_note
    FROM transactions t
    WHERE t.folio_id IS NULL
    ORDER BY t.id
    LIMIT 10
''')
unmatched = cursor.fetchall()
for i, t in enumerate(unmatched, 1):
    print(f"\n{i}. Transaction ID: {t['id']}")
    print(f"   Raw folio number: '{t['source_folio_number']}'")
    print(f"   Normalized folio: '{t['normalized_folio_number']}'")
    print(f"   Scheme name (Transaction.scheme_name): '{t['scheme_name']}'")
    print(f"   IWELL code: '{t['source_iwell_code']}'")
    print(f"   Client name: '{t['source_client_name']}'")
    print(f"   Match status: {t['match_status']}")
    print(f"   Review note: {t['review_note']}")

print("\n" + "=" * 80)
print("3. FOLIO IDENTIFIER COMPARISON")
print("=" * 80)

cursor.execute('''
    SELECT DISTINCT source_folio_number, normalized_folio_number
    FROM transactions
    LIMIT 20
''')
print("\nTransaction folio number formats (first 20):")
for row in cursor.fetchall():
    print(f"  Source: '{row['source_folio_number']}' -> Normalized: '{row['normalized_folio_number']}'")

cursor.execute('''
    SELECT DISTINCT folio_number, normalized_folio_number
    FROM folios
    LIMIT 20
''')
print("\nFolio folio number formats (first 20):")
for row in cursor.fetchall():
    print(f"  Folio: '{row['folio_number']}' -> Normalized: '{row['normalized_folio_number']}'")

cursor.execute('''
    SELECT COUNT(*) 
    FROM (
        SELECT DISTINCT normalized_folio_number FROM transactions
        INTERSECT
        SELECT DISTINCT normalized_folio_number FROM folios
    )
''')
print(f"\nOverlap in normalized folio numbers between transactions and folios: {cursor.fetchone()[0]}")

print("\n" + "=" * 80)
print("4. SCHEME NAME / KEY COMPARISON")
print("=" * 80)

cursor.execute('''
    SELECT DISTINCT source_scheme_name
    FROM transactions
    WHERE source_scheme_name IS NOT NULL
    LIMIT 30
''')
print("\nTransaction source_scheme_names:")
for row in cursor.fetchall():
    print(f"  '{row['source_scheme_name']}'")

cursor.execute('''
    SELECT DISTINCT s.name, s.name_key
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    LIMIT 30
''')
print("\nFolio scheme names and keys:")
for row in cursor.fetchall():
    print(f"  Scheme: '{row['name']}' -> Key: '{row['name_key']}'")

print("\n" + "=" * 80)
print("5. CLIENT IDENTIFIER COMPARISON")
print("=" * 80)

cursor.execute('''
    SELECT DISTINCT source_iwell_code, source_client_name
    FROM transactions
    WHERE source_iwell_code IS NOT NULL
    LIMIT 20
''')
print("\nTransaction client identifiers:")
for row in cursor.fetchall():
    print(f"  IWELL: '{row['source_iwell_code']}', Client: '{row['source_client_name']}'")

cursor.execute('''
    SELECT c.id, c.name, c.iwell_code, c.iwell_code_2, c.app_code
    FROM clients c
    LIMIT 20
''')
print("\nClient table identifiers:")
for row in cursor.fetchall():
    print(f"  ID: {row['id']}, Name: '{row['name']}', IWELL: '{row['iwell_code']}', IWELL2: '{row['iwell_code_2']}', APP: '{row['app_code']}'")

print("\n" + "=" * 80)
print("6. MAPPING PERSISTENCE CHECK")
print("=" * 80)

cursor.execute('SELECT COUNT(*) FROM scheme_benchmarks WHERE status = "reviewed"')
print(f"Reviewed mappings: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM scheme_benchmarks WHERE status = "needs_review"')
print(f"Needs review mappings: {cursor.fetchone()[0]}")

cursor.execute('''
    SELECT sb.scheme_id, s.name, sb.benchmark_name, sb.status, sb.source, sb.normalized_scheme_name
    FROM scheme_benchmarks sb
    JOIN schemes s ON sb.scheme_id = s.id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    LIMIT 20
''')
print("\nNifty 500 TRI mappings:")
for row in cursor.fetchall():
    print(f"  Scheme {row['scheme_id']}: '{row['name']}' -> {row['benchmark_name']} ({row['status']}, {row['source']}) normalized='{row['normalized_scheme_name']}'")

print("\n" + "=" * 80)
print("7. NIFTY 500 TRI FOLIO BREAKDOWN")
print("=" * 80)

cursor.execute('''
    SELECT f.id, f.folio_number, f.value_date, f.first_investment_date,
           COUNT(t.id) as txn_count
    FROM folios f
    LEFT JOIN transactions t ON t.folio_id = f.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    GROUP BY f.id, f.folio_number, f.value_date, f.first_investment_date
''')
nifty500_folios = cursor.fetchall()

total = len(nifty500_folios)
with_txns = sum(1 for f in nifty500_folios if f['txn_count'] > 0)
with_first = sum(1 for f in nifty500_folios if f['first_investment_date'] is not None)
with_val = sum(1 for f in nifty500_folios if f['value_date'] is not None)

print(f"Total Nifty 500 TRI folios: {total}")
print(f"  With linked transactions: {with_txns}")
print(f"  With first_investment_date: {with_first}")
print(f"  With valuation date: {with_val}")

cursor.execute('SELECT COUNT(*) FROM benchmark_levels WHERE benchmark_name = "Nifty 500 TRI"')
tri_levels = cursor.fetchone()[0]
print(f"  TRI levels available: {tri_levels}")

cursor.execute('''
    SELECT MIN(level_date), MAX(level_date) FROM benchmark_levels WHERE benchmark_name = "Nifty 500 TRI"
''')
tri_range = cursor.fetchone()
print(f"  TRI date range: {tri_range[0]} to {tri_range[1]}")

print("\nFirst failing condition per Nifty 500 TRI folio:")
failures = {'no_txns': 0, 'no_first_date': 0, 'no_val_date': 0, 'other': 0}
for f in nifty500_folios:
    if f['txn_count'] == 0:
        failures['no_txns'] += 1
    elif f['first_investment_date'] is None:
        failures['no_first_date'] += 1
    elif f['value_date'] is None:
        failures['no_val_date'] += 1
    else:
        failures['other'] += 1

for reason, count in failures.items():
    print(f"  {reason}: {count}")

print("\nSample folios (first 10):")
for i, f in enumerate(nifty500_folios[:10]):
    print(f"  Folio {f['id']}: {f['folio_number']}, txns={f['txn_count']}, first={f['first_investment_date']}, val={f['value_date']}")

print("\n" + "=" * 80)
print("8. EXACT API RESPONSE FOR NIFTY 500 TRI NUCLEUS")
print("=" * 80)

# Get the graph API response
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
result = r.json()
for c in result['clusters']:
    if 'Nifty 500 TRI' in c['name']:
        stats = c['stats']
        print(f"  {c['name']}: folios={stats['folio_count']}, avg_folio={stats.get('average_folio_return')}, avg_bench={stats.get('average_benchmark_return')}, avg_tri={stats.get('benchmark_tri_return')}, tri_note={stats.get('benchmark_tri_return_note')}")

print("\n" + "=" * 80)
print("9. REFRESH BENCHMARK DATA - FRONTEND ENDPOINT CHECK")
print("=" * 80)

# Check the refresh endpoint
r = requests.post('http://127.0.0.1:8000/api/v1/benchmarks/levels/refresh', json={'years': 10})
print(f"POST /api/v1/benchmarks/levels/refresh status: {r.status_code}")
try:
    print(f"Response: {r.json()}")
except:
    print(f"Response text: {r.text}")

# Check if route exists
r = requests.get('http://127.0.0.1:8000/openapi.json')
openapi = r.json()
paths = openapi.get('paths', {})
for path in sorted(paths.keys()):
    if 'refresh' in path.lower() or 'benchmarks/levels' in path:
        methods = list(paths[path].keys())
        print(f"  {methods} {path}")

print("\n" + "=" * 80)
print("10. MAPPING PERSISTENCE DETAIL")
print("=" * 80)

cursor.execute('SELECT COUNT(*) FROM scheme_benchmarks WHERE status = "reviewed"')
print(f"Reviewed mappings: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM scheme_benchmarks WHERE status = "needs_review"')
print(f"Needs review mappings: {cursor.fetchone()[0]}")

cursor.execute('''
    SELECT sb.scheme_id, s.name, sb.benchmark_name, sb.status, sb.source, sb.normalized_scheme_name
    FROM scheme_benchmarks sb
    JOIN schemes s ON sb.scheme_id = s.id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    LIMIT 20
''')
print("\nNifty 500 TRI mappings:")
for row in cursor.fetchall():
    print(f"  Scheme {row['scheme_id']}: '{row['name']}' -> {row['benchmark_name']} ({row['status']}, {row['source']}) normalized='{row['normalized_scheme_name']}'")

# Check if reviewed mappings persist after re-import
# Get a list of reviewed scheme names
cursor.execute('''
    SELECT normalized_scheme_name FROM scheme_benchmarks WHERE status = "reviewed"
''')
reviewed_names = [row[0] for row in cursor.fetchall()]
print(f"\nReviewed normalized scheme names: {len(reviewed_names)}")
for name in reviewed_names[:10]:
    print(f"  {name}")

conn.close()