import sqlite3

conn = sqlite3.connect('data/local/mfd.sqlite3')
cursor = conn.cursor()

# Check tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print('Tables:', tables)

# Check benchmark_levels table
cursor.execute('SELECT COUNT(*) FROM benchmark_levels')
count = cursor.fetchone()[0]
print('benchmark_levels count:', count)

if count > 0:
    cursor.execute('SELECT benchmark_name, benchmark_name_key, COUNT(*) as cnt, MIN(level_date) as first_date, MAX(level_date) as last_date FROM benchmark_levels GROUP BY benchmark_name_key')
    rows = cursor.fetchall()
    for r in rows[:20]:
        print('  {} (key: {}): {} levels, {} to {}'.format(r[0], r[1], r[2], r[3], r[4]))
else:
    print('  Table is empty')

# Check schema
cursor.execute('PRAGMA table_info(benchmark_levels)')
schema = cursor.fetchall()
print('\nSchema:')
for s in schema:
    print('  {}'.format(s))

# Check benchmark_mappings table
cursor.execute('SELECT COUNT(*) FROM benchmark_mappings')
count = cursor.fetchone()[0]
print('\nbenchmark_mappings count:', count)

if count > 0:
    cursor.execute('SELECT scheme_name, benchmark_name, status FROM benchmark_mappings LIMIT 10')
    rows = cursor.fetchall()
    for r in rows:
        print('  {} -> {} ({})'.format(r[0], r[1], r[2]))

conn.close()