import sqlite3
import requests

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 60)
print("LIVE DATABASE VERIFICATION")
print("=" * 60)

# 1-6. Transaction linkage counts
cursor.execute('SELECT COUNT(*) FROM transactions')
total_txns = cursor.fetchone()[0]
print(f"1. Total transactions: {total_txns}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE folio_id IS NOT NULL')
print(f"2. Transactions with folio_id NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NOT NULL')
print(f"3. Transactions with scheme_id NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_name IS NOT NULL')
print(f"4. Transactions with scheme_name NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(*) FROM folios WHERE first_investment_date IS NOT NULL')
print(f"5. Folios with first_investment_date NOT NULL: {cursor.fetchone()[0]}")

cursor.execute('SELECT COUNT(DISTINCT f.id) FROM folios f JOIN transactions t ON t.folio_id = f.id')
print(f"6. Folios with at least one linked transaction: {cursor.fetchone()[0]}")

cursor.execute('SELECT match_status, COUNT(*) FROM transactions GROUP BY match_status')
print("7. Unmatched transactions by match_status:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}")

# Nifty 500 TRI nucleus
cursor.execute('''
    SELECT f.id, f.folio_number, f.first_investment_date, f.value_date,
           COUNT(t.id) as txn_count
    FROM folios f
    LEFT JOIN transactions t ON t.folio_id = f.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    GROUP BY f.id, f.folio_number, f.first_investment_date, f.value_date
''')
nifty500 = cursor.fetchall()
total = len(nifty500)
with_txns = sum(1 for f in nifty500 if f['txn_count'] > 0)
with_first = sum(1 for f in nifty500 if f['first_investment_date'] is not None)
with_val = sum(1 for f in nifty500 if f['value_date'] is not None)

print(f"\nNifty 500 TRI nucleus:")
print(f"  Folio count: {total}")
print(f"  Folios with linked transactions: {sum(1 for f in nifty500 if f['txn_count'] > 0)}")
print(f"  Folios with first_investment_date: {sum(1 for f in nifty500 if f['first_investment_date'] is not None)}")
print(f"  Folios with valuation date: {sum(1 for f in nifty500 if f['value_date'] is not None)}")

# 10 unmatched examples
cursor.execute('''
    SELECT t.id, t.source_folio_number, t.normalized_folio_number,
           t.scheme_name, t.source_iwell_code, t.source_client_name,
           t.match_status, t.review_note
    FROM transactions t
    WHERE t.folio_id IS NULL
    ORDER BY t.id
    LIMIT 10
''')
unmatched = cursor.fetchall()
print("\n10 Unmatched examples:")
for i, t in enumerate(cursor.fetchall(), 1):
    print(f"  {i}. Folio={t['source_folio_number']} norm={t['normalized_folio_number']} scheme={t['scheme_name']} iwell={t['source_iwell_code']} client={t['source_client_name']} status={t['match_status']} reason={t['review_note']}")

conn.close()

# Graph API
import requests
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=30)
result = r.json()
for c in result['clusters']:
    if 'Nifty 500 TRI' in c['name']:
        stats = c['stats']
        print(f"\nNifty 500 TRI nucleus:")
        print(f"  Average folio return: {stats.get('average_folio_return')}")
        print(f"  Benchmark TRI return: {stats.get('benchmark_tri_return')}")
        print(f"  Difference: {stats.get('benchmark_return_difference')}")
        print(f"  TRI note: {stats.get('benchmark_tri_return_note')}")

# Graph summary
summary = result['summary']
print(f"\nGraph summary:")
print(f"  Ahead: {summary['ahead']}")
print(f"  Behind: {summary['behind']}")
print(f"  Not available: {summary['not_available']}")
print(f"  Needs review: {summary['needs_review']}")