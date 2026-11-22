import sqlite3
conn = sqlite3.connect(r'C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/data/local/mfd.sqlite3')
cur = conn.cursor()
cur.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = [row[0] for row in cur.fetchall()]
print(tables)
conn.close()