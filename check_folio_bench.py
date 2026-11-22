import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check folios in Nifty 500 TRI cluster
c.execute('''
    SELECT f.folio_number, f.scheme_id, s.name as scheme_name,
           sb.benchmark_name as mapping_benchmark, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.benchmark_name = 'Nifty 500 TRI'
    LIMIT 10
''')
rows = c.fetchall()
print('Folios with Nifty 500 TRI mapping:')
for row in rows:
    print('  folio:', row[0], 'scheme_id:', row[1], 'scheme:', row[2], 'mapping.benchmark:', row[3], 'status:', row[4])

# Check specific folios
c.execute('''
    SELECT f.folio_number, f.scheme_id, s.name as scheme_name,
           sb.benchmark_name, sb.status as mapping_status
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.benchmark_name = 'Nifty 500 TRI'
    AND f.folio_number IN ('1000322442', '1000325784', '1000326786', '1000388557')
''')
rows = c.fetchall()
print('\nSpecific folios:')
for row in rows:
    print('  folio:', row[0], 'scheme:', row[2], 'benchmark:', row[3], 'status:', row[4])

conn.close()