import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Folios with their benchmark mapping status
print('=== FOLIO BENCHMARK STATUS ===')
c.execute('''
    SELECT f.match_status, sb.status as benchmark_status, COUNT(*) as cnt
    FROM folios f
    LEFT JOIN schemes s ON f.scheme_id = s.id
    LEFT JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    GROUP BY f.match_status, sb.status
    ORDER BY cnt DESC
''')
for row in c.fetchall():
    print(f'  folio_match={row[0]}, benchmark_status={row[1]}: {row[2]}')

# Folios with first_investment_date breakdown
print('\n=== FOLIOS FIRST INVESTMENT DATE ===')
c.execute('''
    SELECT 
        CASE WHEN first_investment_date IS NOT NULL THEN 'has_date' ELSE 'no_date' END as has_date,
        COUNT(*) as cnt
    FROM folios
    GROUP BY has_date
''')
for row in c.fetchall():
    print(f'  {row[0]}: {row[1]}')

# Folios with transactions
print('\n=== FOLIOS WITH TRANSACTIONS ===')
c.execute('''
    SELECT 
        CASE WHEN f.id IN (SELECT DISTINCT folio_id FROM transactions WHERE folio_id IS NOT NULL) 
             THEN 'has_txn' ELSE 'no_txn' END as has_txn,
        COUNT(*) as cnt
    FROM folios f
    GROUP BY has_txn
''')
for row in c.fetchall():
    print(f'  {row[0]}: {row[1]}')

# Nifty 500 TRI folios
print('\n=== NIFTY 500 TRI FOLIOS ===')
c.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, f.first_investment_date, f.aum,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.benchmark_name = 'Nifty 500 TRI'
''')
rows = c.fetchall()
print(f'Folios mapped to Nifty 500 TRI: {len(rows)}')
for row in rows[:10]:
    print(f'  folio={row[1]}, scheme_id={row[2]}, first_inv={row[3]}, aum={row[4]}, benchmark={row[5]}, status={row[6]}')

# Check benchmark levels for Nifty 500 TRI
print('\n=== NIFTY 500 TRI BENCHMARK LEVELS ===')
c.execute('''
    SELECT COUNT(*), MIN(date), MAX(date)
    FROM benchmark_levels
    WHERE benchmark_name = 'Nifty 500 TRI'
''')
row = c.fetchone()
print(f'  Level count: {row[0]}, Min date: {row[1]}, Max date: {row[2]}')

# Folios with valuation date
print('\n=== FOLIOS VALUATION DATE ===')
c.execute('SELECT COUNT(*) FROM folios WHERE value_date IS NOT NULL')
print(f'Folios with value_date: {c.fetchone()[0]}')

# Check clients
print('\n=== CLIENTS ===')
c.execute('SELECT id, name, iwell_code FROM clients WHERE name LIKE "%arijit%" OR name LIKE "%ARIJIT%"')
for row in c.fetchall():
    print(f'  id={row[0]}, name={row[1]}, iwell_code={row[2]}')

# Folios for this client
c.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, f.client_id, f.first_investment_date, f.aum
    FROM folios f
    JOIN clients c ON f.client_id = c.id
    WHERE c.name LIKE "%arijit%" OR c.name LIKE "%ARIJIT%"
''')
rows = c.fetchall()
print(f'\nFolios for ARIJIT client: {len(rows)}')
for row in rows[:20]:
    print(f'  folio={row[1]}, scheme_id={row[2]}, client_id={row[3]}, first_inv={row[4]}, aum={row[5]}')

# Check transactions for this client's folios
if rows:
    folio_ids = [r[0] for r in rows]
    placeholders = ','.join('?' * len(folio_ids))
    c.execute(f'''
        SELECT t.folio_id, t.scheme_id, t.transaction_date, t.amount, t.transaction_type
        FROM transactions t
        WHERE t.folio_id IN ({placeholders})
    ''', folio_ids)
    txns = c.fetchall()
    print(f'\nTransactions for ARIJIT folios: {len(txns)}')
    for row in txns[:10]:
        print(f'  folio_id={row[0]}, scheme_id={row[1]}, date={row[2]}, amount={row[3]}, type={row[4]}')

conn.close()