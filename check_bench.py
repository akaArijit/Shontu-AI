import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
c = conn.cursor()
c.execute('''
    SELECT sb.benchmark_name, s.name
    FROM scheme_benchmarks sb
    JOIN schemes s ON sb.scheme_id = s.id
    WHERE sb.benchmark_name LIKE 'Nifty 500%'
''')
for row in c.fetchall():
    print('  benchmark:', row[0], '| scheme:', row[1])
conn.close()