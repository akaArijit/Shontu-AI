import sqlite3
from mfd_dashboard.core.paths import DATABASE_PATH
print('DATABASE_PATH:', DATABASE_PATH)
print('str(DATABASE_PATH):', str(DATABASE_PATH))
conn = sqlite3.connect(str(DATABASE_PATH))
cursor = conn.cursor()
cursor.execute('SELECT benchmark_name_key, level_date, level FROM benchmark_levels ORDER BY benchmark_name_key, level_date')
rows = cursor.fetchall()
print('Rows:', len(rows))
if rows:
    print('First row:', rows[0])
conn.close()