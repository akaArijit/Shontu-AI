import sqlite3

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
cursor = conn.cursor()

# Check scheme_benchmarks table
cursor.execute('SELECT sb.scheme_id, s.name, sb.benchmark_name, sb.status, sb.source FROM scheme_benchmarks sb JOIN schemes s ON sb.scheme_id = s.id WHERE sb.benchmark_name IS NOT NULL')
print('Scheme Benchmarks:')
for row in cursor.fetchall():
    print(f'  Scheme {row[0]}: {row[1]} -> {row[2]} ({row[3]}, {row[4]})')

# Check folios
cursor.execute('SELECT f.id, f.folio_number, f.scheme_id, f.client_id, f.aum, f.value_date FROM folios f ORDER BY f.folio_number')
print('\nFolios:')
for row in cursor.fetchall():
    print(f'  Folio {row[0]}: {row[1]}, scheme={row[2]}, client={row[3]}, aum={row[4]}, value_date={row[5]}')

# Check transactions
cursor.execute('SELECT t.id, t.folio_id, t.scheme_id, t.transaction_date, t.transaction_type, t.amount, t.units, t.nav FROM transactions t ORDER BY t.folio_id, t.transaction_date')
print('\nTransactions:')
for row in cursor.fetchall():
    print(f'  Txn {row[0]}: folio={row[1]}, scheme={row[2]}, date={row[3]}, type={row[4]}, amt={row[5]}, units={row[6]}, nav={row[7]}')

# Check benchmark_levels for Nifty 500 TRI
cursor.execute('SELECT COUNT(*), MIN(level_date), MAX(level_date) FROM benchmark_levels WHERE benchmark_name = "Nifty 500 TRI"')
print('\nNifty 500 TRI levels:', cursor.fetchone())

# Check folios with Nifty 500 TRI mapping
cursor.execute('''
    SELECT f.id, f.folio_number, f.scheme_id, s.name as scheme_name, sb.benchmark_name, sb.status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
''')
print('\nFolios with Nifty 500 TRI:')
for row in cursor.fetchall():
    print(f'  Folio {row[0]}: {row[1]}, scheme={row[2]} ({row[3]}), bench={row[4]}, status={row[5]}')

# Check transactions for these folios
cursor.execute('''
    SELECT t.id, t.folio_id, t.folio_number, t.scheme_id, t.transaction_date, t.transaction_type, t.amount, t.units, t.nav
    FROM transactions t
    WHERE t.folio_id IN (SELECT f.id FROM folios f JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id WHERE sb.benchmark_name = "Nifty 500 TRI")
    ORDER BY t.folio_id, t.transaction_date
''')
print('\nTransactions for Nifty 500 TRI folios:')
for row in cursor.fetchall():
    print(f'  Txn {row[0]}: folio={row[1]} ({row[2]}), scheme={row[3]}, date={row[4]}, type={row[5]}, amt={row[6]}, units={row[7]}, nav={row[8]}')

# Check transaction counts per folio
cursor.execute('''
    SELECT f.id, f.folio_number, COUNT(t.id) as txn_count
    FROM folios f
    LEFT JOIN transactions t ON t.folio_id = f.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    GROUP BY f.id, f.folio_number
''')
print('\nTransaction counts per Nifty 500 TRI folio:')
for row in cursor.fetchall():
    print(f'  Folio {row[0]}: {row[1]}, txn_count={row[2]}')

# Check first investment dates and valuation dates
cursor.execute('''
    SELECT f.id, f.folio_number, f.value_date,
           MIN(t.transaction_date) as first_txn_date
    FROM folios f
    LEFT JOIN transactions t ON t.folio_id = f.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    GROUP BY f.id, f.folio_number, f.value_date
''')
print('\nFolio dates for Nifty 500 TRI:')
for row in cursor.fetchall():
    print(f'  Folio {row[0]}: {row[1]}, value_date={row[2]}, first_txn={row[3]}')

# Check if transactions have folio_id populated
cursor.execute('SELECT COUNT(*) FROM transactions WHERE folio_id IS NOT NULL')
print(f'\nTransactions with folio_id: {cursor.fetchone()[0]}')

cursor.execute('SELECT COUNT(*) FROM transactions')
print(f'Total transactions: {cursor.fetchone()[0]}')

conn.close()