import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Transaction linkage
print('=== TRANSACTION LINKAGE ===')
c.execute('SELECT COUNT(*) FROM transactions')
print(f'Total transactions: {c.fetchone()[0]}')

c.execute('SELECT COUNT(*) FROM transactions WHERE folio_id IS NOT NULL')
print(f'Transactions with folio_id NOT NULL: {c.fetchone()[0]}')

c.execute('SELECT COUNT(*) FROM transactions WHERE scheme_id IS NOT NULL')
print(f'Transactions with scheme_id NOT NULL: {c.fetchone()[0]}')

c.execute("SELECT COUNT(*) FROM transactions WHERE scheme_name IS NOT NULL AND scheme_name != ''")
print(f'Transactions with scheme_name NOT NULL: {c.fetchone()[0]}')

c.execute('SELECT match_status, COUNT(*) FROM transactions GROUP BY match_status')
for row in c.fetchall():
    print(f'  match_status={row[0]}: {row[1]}')

# Folios with first_investment_date
c.execute('SELECT COUNT(*) FROM folios WHERE first_investment_date IS NOT NULL')
print(f'Folios with first_investment_date NOT NULL: {c.fetchone()[0]}')

# Folios with at least one linked transaction
c.execute('SELECT COUNT(DISTINCT folio_id) FROM transactions WHERE folio_id IS NOT NULL')
print(f'Folios with at least one linked transaction: {c.fetchone()[0]}')

# Unmatched transaction examples
print()
print('=== UNMATCHED TRANSACTION EXAMPLES (10) ===')
c.execute('''
    SELECT source_folio_number, normalized_folio_number, scheme_name, 
           source_iwell_code, source_client_name, match_status, review_note
    FROM transactions 
    WHERE match_status != 'matched'
    LIMIT 10
''')
for row in c.fetchall():
    print(f'  folio={row[0]}, norm={row[1]}, scheme={row[2]}, iwell={row[3]}, client={row[4]}, status={row[5]}, note={row[6]}')

# Folios count
c.execute('SELECT COUNT(*) FROM folios')
print(f'\nTotal folios: {c.fetchone()[0]}')

# Schemes
c.execute('SELECT COUNT(*) FROM schemes')
print(f'Total schemes: {c.fetchone()[0]}')

# Benchmark mappings
c.execute('SELECT status, COUNT(*) FROM scheme_benchmarks GROUP BY status')
for row in c.fetchall():
    print(f'  scheme_benchmarks status={row[0]}: {row[1]}')

conn.close()