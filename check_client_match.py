import sqlite3
conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=== CLIENT TABLE SEARCH ===")
cursor.execute('SELECT id, name, iwell_code, iwell_code_2, app_code FROM clients WHERE name LIKE "%GITA%" OR name LIKE "%MALHOTRA%" OR name LIKE "%RAJESH%" OR name LIKE "%MEHTA%"')
for row in cursor.fetchall():
    print(f'Client: id={row[0]} name={row[1]} iwell={row[2]} iwell2={row[3]} app={row[4]}')

print("\n=== CLIENT IDENTIFIERS FOR IWELL 300000001, 300000002 ===")
cursor.execute('SELECT client_id, identifier_type, value, normalized_value FROM client_identifiers WHERE value IN ("300000001", "300000002") OR normalized_value IN ("300000001", "300000002")')
for row in cursor.fetchall():
    print(f'Identifier: client_id={row[0]} type={row[1]} value={row[2]} norm={row[3]}')

print("\n=== CLIENTS WITH IWELL 300000001 or 300000002 ===")
cursor.execute('SELECT id, name, iwell_code, iwell_code_2 FROM clients WHERE iwell_code IN ("300000001", "300000002") OR iwell_code_2 IN ("300000001", "300000002")')
for row in cursor.fetchall():
    print(f'Client: id={row[0]} name={row[1]} iwell={row[2]} iwell2={row[3]}')

print("\n=== FOLIOS FOR CLIENTS WITH IWELL 300000001/300000002 ===")
cursor.execute('''
    SELECT f.id, f.folio_number, f.normalized_folio_number, f.client_id, f.scheme_id, s.name
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    WHERE f.client_id IN (
        SELECT id FROM clients WHERE iwell_code IN ("300000001", "300000002") OR iwell_code_2 IN ("300000001", "300000002")
    )
''')
for row in cursor.fetchall():
    print(f'folio_id={row[0]} folio={row[1]} norm={row[2]} client_id={row[3]} scheme_id={row[4]} scheme={row[5]}')

# Check transaction IWELL codes
print("\n=== TRANSACTION IWELL CODES ===")
cursor.execute('SELECT DISTINCT source_iwell_code, source_client_name FROM transactions WHERE source_iwell_code IS NOT NULL LIMIT 30')
for row in cursor.fetchall():
    print(f'  iwell={row[0]} client={row[1]}')

conn.close()