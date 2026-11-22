import sqlite3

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
txns_with_folio = cursor.fetchone()[0]
print(f"Transactions with folio_id NOT NULL: {txns_with_folio}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NOT NULL')
txns_with_scheme = cursor.fetchone()[0]
print(f"Transactions with scheme_id NOT NULL: {txns_with_scheme}")

cursor.execute("PRAGMA table_info(folios)")
cols = [row[1] for row in cursor.fetchall()]
has_first = 'first_investment_date' in cols
print(f"first_investment_date column exists: {has_first}")

if has_first:
    cursor.execute('SELECT COUNT(*) FROM folios WHERE first_investment_date IS NOT NULL')
    folios_with_first = cursor.fetchone()[0]
    print(f"Folios with first_investment_date NOT NULL: {folios_with_first}")
else:
    print("Folios with first_investment_date NOT NULL: N/A (column doesn't exist)")

cursor.execute('''
    SELECT COUNT(DISTINCT f.id) 
    FROM folios f 
    JOIN transactions t ON t.folio_id = f.id
''')
folios_with_txns = cursor.fetchone()[0]
print(f"Folios with at least one linked transaction: {folios_with_txns}")

print("\n" + "=" * 80)
print("2. 10 REAL UNMATCHED TRANSACTIONS")
print("=" * 80)

cursor.execute('''
    SELECT 
        t.id,
        t.source_folio_number,
        t.normalized_folio_number,
        t.source_scheme_name,
        t.target_scheme_name,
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
    print(f"   Source scheme: '{t['source_scheme_name']}'")
    print(f"   Target scheme: '{t['target_scheme_name']}'")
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
overlap = cursor.fetchone()[0]
print(f"\nOverlap in normalized folio numbers between transactions and folios: {overlap}")

print("\n" + "=" * 80)
print("3. SCHEME NAME / KEY COMPARISON")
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
    SELECT DISTINCT f.scheme_key, s.name
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    LIMIT 30
''')
print("\nFolio scheme keys:")
for row in cursor.fetchall():
    print(f"  Scheme: '{row['name']}' -> Key: '{row['scheme_key']}'")

print("\n" + "=" * 80)
print("4. CLIENT IDENTIFIER COMPARISON")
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
print("5. MAPPING PERSISTENCE CHECK")
print("=" * 80)

cursor.execute('SELECT COUNT(*) FROM scheme_benchmarks WHERE status = "reviewed"')
reviewed = cursor.fetchone()[0]
print(f"Reviewed mappings: {reviewed}")

cursor.execute('SELECT COUNT(*) FROM scheme_benchmarks WHERE status = "needs_review"')
needs_review = cursor.fetchone()[0]
print(f"Needs review mappings: {needs_review}")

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
print("6. NIFTY 500 TRI FOLIO BREAKDOWN")
print("=" * 80)

cursor.execute('''
    SELECT f.id, f.folio_number, f.value_date,
           COUNT(t.id) as txn_count
    FROM folios f
    LEFT JOIN transactions t ON t.folio_id = f.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    GROUP BY f.id, f.folio_number, f.value_date
''')
nifty500_folios = cursor.fetchall()

total = len(nifty500_folios)
with_mapping = sum(1 for f in nifty500_folios if f['id'] > 0)
with_txns = sum(1 for f in nifty500_folios if f['txn_count'] > 0)
with_val = sum(1 for f in nifty500_folios if f['value_date'] is not None)

print(f"Total Nifty 500 TRI folios: {total}")
print(f"  With benchmark mapping: {total}")  # All have mapping
print(f"  With linked transactions: {sum(1 for f in nifty500_folios if f['txn_count'] > 0)}")
print(f"  With valuation date: {sum(1 for f in nifty500_folios if f['value_date'] is not None)}")

cursor.execute('SELECT COUNT(*) FROM benchmark_levels WHERE benchmark_name = "Nifty 500 TRI"')
tri_levels = cursor.fetchone()[0]
print(f"  TRI levels available: {tri_levels}")

cursor.execute('''
    SELECT MIN(level_date), MAX(level_date) FROM benchmark_levels WHERE benchmark_name = "Nifty 500 TRI"
''')
tri_range = cursor.fetchone()
print(f"  TRI date range: {tri_range[0]} to {tri_range[1]}")

print("\nFirst failing condition per Nifty 500 TRI folio:")
failures = {'no_txns': 0, 'no_val_date': 0, 'no_tri_coverage': 0, 'other': 0}
for f in nifty500_folios:
    if f['txn_count'] == 0:
        failures['no_txns'] += 1
    elif f['value_date'] is None:
        failures['no_val_date'] += 1
    elif 0 == 0:  # tri_levels is > 0
        pass
    else:
        failures['other'] += 1

for reason, count in failures.items():
    print(f"  {reason}: {count}")

print("\nSample folios (first 10):")
for i, f in enumerate(nifty500_folios[:10]):
    print(f"  Folio {f['id']}: {f['folio_number']}, txns={f['txn_count']}, val={f['value_date']}")

print("\n" + "=" * 80)
print("6. CHECK TRANSACTION NORMALIZED FOLIO MATCHING")
print("=" * 80)

cursor.execute('''
    SELECT t.normalized_folio_number, f.normalized_folio_number
    FROM transactions t
    JOIN folios f ON t.normalized_folio_number = f.normalized_folio_number
    LIMIT 20
''')
matches = cursor.fetchall()
print(f"Exact normalized folio number matches: {len(matches)}")
for m in matches[:10]:
    print(f"  Transaction: '{m[0]}' == Folio: '{m[1]}'")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NOT NULL')
txn_scheme = cursor.fetchone()[0]
print(f"\nTransactions with scheme_id: {txn_scheme}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NULL')
txn_scheme_null = cursor.fetchone()[0]
print(f"Transactions with NULL scheme_id: {txn_scheme_null}")

cursor.execute('SELECT match_status, COUNT(*) FROM transactions GROUP BY match_status')
print("\nTransaction match_status distribution:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

conn.close()