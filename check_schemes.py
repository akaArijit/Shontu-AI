import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(schemes)')
cols = cursor.fetchall()
print('Schemes columns:', [c[1] for c in cols])
cursor.execute('SELECT * FROM schemes')
rows = cursor.fetchall()
print(f'Total schemes: {len(rows)}')
for row in rows:
    print(row)
conn.close()