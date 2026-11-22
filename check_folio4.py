import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check the folio with number '1000322442'
c.execute('''
    SELECT f.folio_number, f.id, f.scheme_id, s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE f.folio_number = '1000322442'
'''
)
rows = c.fetchall()
print('Folio 1000322442:')
for row in rows:
    print('  folio:', row[0], 'id:', row[1], 'scheme_id:', row[2], 'scheme:', row[3], 'benchmark:', row[4], 'status:', row[5])

# Check all folios with that scheme
c.execute('''
    SELECT f.folio_number, f.id, f.scheme_id, s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE s.name = 'WhiteOak Capital Multi Cap Fund Reg (G)'
'''
)
rows = c.fetchall()
print('\nAll WhiteOak Capital Multi Cap Fund folios:')
for row in rows:
    print('  folio:', row[0], 'id:', row[1], 'scheme:', row[3], 'benchmark:', row[4], 'status:', row[5])

# Check transactions for these folios
c.execute('''
    SELECT f.folio_number, t.id, t.transaction_date, t.amount, t.transaction_type
    FROM folios f
    JOIN transactions t ON f.id = t.folio_id
    WHERE f.folio_number IN ('1000322442', '1000325784', '1000326786', '1000388557')
'''
)
rows = c.fetchall()
print('\nTransactions for these folios:')
for row in rows:
    print('  folio:', row[0], 'txn_id:', row[1], 'date:', row[2], 'amount:', row[3], 'type:', row[4])

conn.close()