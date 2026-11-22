import sqlite3
conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=== FOLIO KEYS ===")
cursor.execute('SELECT normalized_folio_number, scheme_key FROM folios LIMIT 10')
for row in cursor.fetchall():
    print(f'Folio: norm={row[0]} scheme_key={row[1]}')

print()
cursor.execute('SELECT normalized_folio_number, scheme_name FROM transactions LIMIT 10')
for row in cursor.fetchall():
    scheme_key = row[1].lower().replace(' ', ' ') if row[1] else ''
    print(f'Txn: norm_folio={row[0]} scheme_name={row[1]} scheme_key={scheme_key}')

conn.close()