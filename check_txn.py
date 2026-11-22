import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check transactions for folio_id 1134 (which is '1000322442')
c.execute('''
    SELECT t.id, t.folio_id, t.transaction_date, t.amount, t.transaction_type, t.scheme_id
    FROM transactions t
    WHERE t.folio_id = 1134
'''
)
rows = c.fetchall()
print('Transactions for folio_id 1134:')
for row in rows:
    print('  txn_id:', row[0], 'folio_id:', row[1], 'date:', row[2], 'amount:', row[3], 'type:', row[4], 'scheme_id:', row[5])

# Check all transactions for WhiteOak folios
c.execute('''
    SELECT f.folio_number, f.id, t.id, t.transaction_date, t.amount, t.transaction_type
    FROM folios f
    LEFT JOIN transactions t ON f.id = t.folio_id
    WHERE f.scheme_id = (SELECT id FROM schemes WHERE name = 'WhiteOak Capital Multi Cap Fund Reg (G)')
'''
)
rows = c.fetchall()
print('\nAll WhiteOak folios with transactions:')
for row in rows:
    if row[2] is not None:
        print('  folio:', row[0], 'id:', row[1], 'txn_id:', row[2], 'date:', row[3], 'amount:', row[4], 'type:', row[5])

conn.close()