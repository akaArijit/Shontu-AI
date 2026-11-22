import sqlite3

conn = sqlite3.connect(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\data\local\mfd.sqlite3')
cursor = conn.cursor()

# Check transaction folio numbers and their normalized versions
cursor.execute('SELECT DISTINCT source_folio_number, normalized_folio_number FROM transactions LIMIT 20')
print('Sample transaction folio numbers:')
for row in cursor.fetchall():
    print(f'  source={row[0]}, norm={row[1]}')

# Check folio folio numbers and their normalized versions
cursor.execute('SELECT DISTINCT folio_number, normalized_folio_number FROM folios WHERE scheme_id IN (SELECT scheme_id FROM scheme_benchmarks WHERE benchmark_name = "Nifty 500 TRI") LIMIT 20')
print('\nSample Nifty 500 TRI folio numbers:')
for row in cursor.fetchall():
    print(f'  folio={row[0]}, norm={row[1]}')

# Check if there's any overlap
cursor.execute('''
    SELECT DISTINCT t.normalized_folio_number
    FROM transactions t
    WHERE t.normalized_folio_number IN (
        SELECT f.normalized_folio_number 
        FROM folios f 
        JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id 
        WHERE sb.benchmark_name = "Nifty 500 TRI"
    )
    LIMIT 20
''')
print('\nMatching normalized folio numbers:', cursor.fetchall())

# Check transaction scheme_id matching
cursor.execute('''
    SELECT DISTINCT t.scheme_id, s.name
    FROM transactions t
    JOIN schemes s ON t.scheme_id = s.id
    WHERE t.normalized_folio_number IN (
        SELECT f.normalized_folio_number 
        FROM folios f 
        JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id 
        WHERE sb.benchmark_name = "Nifty 500 TRI"
    )
    LIMIT 20
''')
print('\nTransaction scheme_ids for matching folios:', cursor.fetchall())

# Check folio scheme_ids for Nifty 500 TRI
cursor.execute('''
    SELECT DISTINCT f.scheme_id, s.name
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON f.scheme_id = sb.scheme_id
    WHERE sb.benchmark_name = "Nifty 500 TRI"
    LIMIT 20
''')
print('\nFolio scheme_ids for Nifty 500 TRI:', cursor.fetchall())

# Check transaction scheme_ids
cursor.execute('''
    SELECT DISTINCT t.scheme_id, s.name
    FROM transactions t
    JOIN schemes s ON t.scheme_id = s.id
    LIMIT 20
''')
print('\nTransaction scheme_ids:', cursor.fetchall())

conn.close()