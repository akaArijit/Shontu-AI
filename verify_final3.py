import sqlite3

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM transactions WHERE folio_id IS NOT NULL')
print('Transactions with folio_id:', cursor.fetchone()[0])

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NOT NULL')
print('Transactions with scheme_id:', cursor.fetchone()[0])

cursor.execute('SELECT COUNT(*) FROM transactions WHERE scheme_name IS NOT NULL')
print('Transactions with scheme_name:', cursor.fetchone()[0])

cursor.execute('SELECT COUNT(*) FROM folios WHERE first_investment_date IS NOT NULL')
print('Folios with first_investment_date:', cursor.fetchone()[0])

cursor.execute('SELECT COUNT(*) FROM transactions')
print('Total transactions:', cursor.fetchone()[0])

cursor.execute('''
    SELECT f.id, f.folio_number, COUNT(t.id) as txn_count, f.first_investment_date
    FROM folios f
    LEFT JOIN transactions t ON t.folio_id = f.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    GROUP BY f.id, f.folio_number, f.first_investment_date
''')
nifty500 = cursor.fetchall()
print(f'\nNifty 500 TRI folios: {len(nifty500)}')
with_txns = sum(1 for f in nifty500 if f[2] > 0)
with_first = sum(1 for f in nifty500 if f[3] is not None)
print(f'  With transactions: {with_txns}')
print(f'  With first_investment_date: {with_first}')

for f in nifty500[:5]:
    print(f'  Folio {f[0]}: {f[1]}, txns={f[2]}, first={f[3]}')

conn.close()