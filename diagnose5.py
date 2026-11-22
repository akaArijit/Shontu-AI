import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check ARIJIT client
print('=== ARIJIT CLIENT ===')
c.execute('SELECT id, name, iwell_code, iwell_code_2, app_code FROM clients WHERE name LIKE "%arijit%" OR name LIKE "%ARIJIT%"')
rows = c.fetchall()
for row in rows:
    print(f'  id={row[0]}, name={row[1]}, iwell_code={row[2]}, iwell_code_2={row[3]}, app_code={row[4]}')

# Check folios for this client
for row in rows:
    client_id = row[0]
    c.execute('''
        SELECT f.id, f.folio_number, f.scheme_id, f.first_investment_date, f.aum, f.value_date,
           s.name as scheme_name
        FROM folios f
        JOIN schemes s ON f.scheme_id = s.id
        WHERE f.client_id = ?
    ''', (client_id,))
    folios = c.fetchall()
    print(f'\nFolios for client_id={client_id} ({row[1]}): {len(folios)}')
    for f in folios:
        print(f'  folio={f[1]}, scheme={f[6]}, first_inv={f[3]}, aum={f[4]}, value_date={f[5]}')

# Check transactions for these folios
for row in rows:
    client_id = row[0]
    c.execute('''
        SELECT f.id
        FROM folios f
        WHERE f.client_id = ?
    ''', (client_id,))
    folio_ids = [r[0] for r in c.fetchall()]
    if folio_ids:
        placeholders = ','.join('?' * len(folio_ids))
        c.execute(f'''
            SELECT t.folio_id, t.scheme_id, t.transaction_date, t.amount, t.transaction_type, t.match_status
            FROM transactions t
            WHERE t.folio_id IN ({placeholders})
        ''', folio_ids)
        txns = c.fetchall()
        print(f'\nTransactions for client_id={client_id} folios: {len(txns)}')
        for t in txns[:10]:
            print(f'  folio_id={t[0]}, scheme_id={t[1]}, date={t[2]}, amount={t[3]}, type={t[4]}, status={t[5]}')

# Check the graph filter - what client_id does it use?
# Let's check the search API
import requests
r = requests.get('http://127.0.0.1:8000/api/v1/clients')
print('\n=== CLIENTS API ===')
data = r.json()
clients = data.get('clients', [])
for c in clients:
    if 'arijit' in c['name'].lower() or 'ARIJIT' in c['name']:
        print(f'  id={c["id"]}, name={c["name"]}, folio_count={c["folio_count"]}')

# Check benchmark coverage API for details
print('\n=== BENCHMARK COVERAGE ===')
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage')
data = r.json()
summary = data.get('summary', {})
print(f'Summary: {summary}')

# Check the needs_review breakdown
print('\n=== NEEDS REVIEW BREAKDOWN ===')
# For each of the 446 folios with needs_review, classify the first failing condition
# Let's check folios with needs_review performance
c.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, f.first_investment_date, f.aum, f.value_date,
           s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.status = 'needs_review'
    LIMIT 20
''')
rows = c.fetchall()
print(f'Folios with needs_review mapping: {len(rows)} (showing first 20)')
for row in rows:
    print(f'  folio={row[1]}, scheme={row[6]}, benchmark={row[7]}, mapping_status={row[8]}, first_inv={row[3]}, aum={row[4]}, value_date={row[5]}')

# Check folios with reviewed mapping but no benchmark levels
c.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, f.first_investment_date, f.aum, f.value_date,
           s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.status = 'reviewed'
      AND sb.benchmark_name IN (
          SELECT benchmark_name FROM benchmark_levels GROUP BY benchmark_name HAVING COUNT(*) = 0
      )
    LIMIT 20
''')
rows = c.fetchall()
print(f'\nFolios with reviewed mapping but NO benchmark levels: {len(rows)} (showing first 20)')
for row in rows:
    print(f'  folio={row[1]}, scheme={row[6]}, benchmark={row[7]}, mapping_status={row[8]}, first_inv={row[3]}, aum={row[4]}, value_date={row[5]}')

# Check folios with reviewed mapping AND benchmark levels but no transactions
c.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, f.first_investment_date, f.aum, f.value_date,
           s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.status = 'reviewed'
      AND sb.benchmark_name IN (
          SELECT benchmark_name FROM benchmark_levels GROUP BY benchmark_name HAVING COUNT(*) > 0
      )
      AND f.id NOT IN (SELECT DISTINCT folio_id FROM transactions WHERE folio_id IS NOT NULL)
    LIMIT 20
''')
rows = c.fetchall()
print(f'\nFolios with reviewed mapping + benchmark levels but NO transactions: {len(rows)} (showing first 20)')
for row in rows:
    print(f'  folio={row[1]}, scheme={row[6]}, benchmark={row[7]}, mapping_status={row[8]}, first_inv={row[3]}, aum={row[4]}, value_date={row[5]}')

# Check folios with reviewed mapping + benchmark levels + transactions but no first_investment_date
c.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, f.first_investment_date, f.aum, f.value_date,
           s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.status = 'reviewed'
      AND sb.benchmark_name IN (
          SELECT benchmark_name FROM benchmark_levels GROUP BY benchmark_name HAVING COUNT(*) > 0
      )
      AND f.id IN (SELECT DISTINCT folio_id FROM transactions WHERE folio_id IS NOT NULL)
      AND f.first_investment_date IS NULL
    LIMIT 20
''')
rows = c.fetchall()
print(f'\nFolios with reviewed mapping + benchmark levels + transactions but NO first_investment_date: {len(rows)} (showing first 20)')
for row in rows:
    print(f'  folio={row[1]}, scheme={row[6]}, benchmark={row[7]}, mapping_status={row[8]}, first_inv={row[3]}, aum={row[4]}, value_date={row[5]}')

conn.close()