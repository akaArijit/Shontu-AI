import sqlite3

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
cursor = conn.cursor()

# Check if transactions have folio_id populated
cursor.execute('SELECT COUNT(*) FROM transactions WHERE folio_id IS NOT NULL')
print(f'Transactions with folio_id: {cursor.fetchone()[0]}')

cursor.execute('SELECT COUNT(*) FROM transactions')
print(f'Total transactions: {cursor.fetchone()[0]}')

# Check transaction columns
cursor.execute('PRAGMA table_info(transactions)')
print('\nTransactions schema:')
for row in cursor.fetchall():
    print(f'  {row[1]}: {row[2]}')

# Check if transactions have folio_id column
cursor.execute('SELECT folio_id FROM transactions LIMIT 5')
print('\nSample folio_ids:', cursor.fetchall())

# Check folio_id for Nifty 500 TRI folios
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
    if row[2] > 0:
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

# Check transaction details for Nifty 500 TRI folios using source_folio_number matching
cursor.execute('''
    SELECT t.id, t.source_folio_number, t.normalized_folio_number, t.scheme_id, t.transaction_date, t.transaction_type, t.amount, t.units, t.nav
    FROM transactions t
    WHERE t.normalized_folio_number IN (
        SELECT f.normalized_folio_number 
        FROM folios f 
        JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id 
        WHERE sb.benchmark_name = "Nifty 500 TRI"
    )
    ORDER BY t.normalized_folio_number, t.transaction_date
''')
print('\nTransactions matching Nifty 500 TRI folios by normalized_folio_number:')
count = 0
for row in cursor.fetchall():
    if count < 20:
        print(f'  Txn {row[0]}: folio={row[1]}, norm_folio={row[2]}, scheme={row[3]}, date={row[4]}, type={row[5]}, amt={row[6]}, units={row[7]}, nav={row[8]}')
    count += 1
print(f'  ... total matching: {count}')

# Check if folios have client_id
cursor.execute('SELECT f.id, f.folio_number, f.client_id, f.scheme_id FROM folios f JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id WHERE sb.benchmark_name = "Nifty 500 TRI"')
print('\nFolio client_ids for Nifty 500 TRI:')
for row in cursor.fetchall():
    if row[2] is None:
        print(f'  Folio {row[0]}: {row[1]}, client_id={row[2]}, scheme={row[3]} <- NULL CLIENT')

conn.close()