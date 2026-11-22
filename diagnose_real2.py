import sqlite3

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 80)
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
    SELECT DISTINCT s.name, s.name_key
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    LIMIT 30
''')
print("\nFolio scheme names and keys:")
for row in cursor.fetchall():
    print(f"  Scheme: '{row['name']}' -> Key: '{row['name_key']}'")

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
with_txns = sum(1 for f in nifty500_folios if f['txn_count'] > 0)
with_val = sum(1 for f in nifty500_folios if f['value_date'] is not None)

print(f"Total Nifty 500 TRI folios: {len(nifty500_folios)}")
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
failures = {'no_txns': 0, 'no_val_date': 0, 'other': 0}
for f in nifty500_folios:
    if f['txn_count'] == 0:
        failures['no_txns'] += 1
    elif f['value_date'] is None:
        failures['no_val_date'] += 1
    else:
        failures['other'] += 1

for reason, count in failures.items():
    print(f"  {reason}: {count}")

print("\nSample folios (first 10):")
for i, f in enumerate(nifty500_folios[:10]):
    print(f"  Folio {f['id']}: {f['folio_number']}, txns={f['txn_count']}, val={f['value_date']}")

conn.close()