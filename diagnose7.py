import sqlite3
import requests

conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check mapping persistence - reviewed mappings before/after re-import
# Let's check the scheme_benchmarks table
print('=== MAPPING PERSISTENCE ===')
c.execute('''
    SELECT sb.scheme_id, s.name, sb.benchmark_name, sb.status, sb.source, sb.notes, sb.updated_at
    FROM scheme_benchmarks sb
    JOIN schemes s ON sb.scheme_id = s.id
    WHERE sb.status = 'reviewed'
    ORDER BY s.name
''')
rows = c.fetchall()
print('Reviewed mappings (%d):' % len(rows))
for row in rows[:30]:
    print('  scheme=%s, benchmark=%s, status=%s, source=%s, updated=%s' % (row[1], row[2], row[3], row[4], row[6]))

# Check needs_review mappings
c.execute('''
    SELECT sb.scheme_id, s.name, sb.benchmark_name, sb.status, sb.source, sb.notes
    FROM scheme_benchmarks sb
    JOIN schemes s ON sb.scheme_id = s.id
    WHERE sb.status = 'needs_review'
    ORDER BY s.name
''')
rows = c.fetchall()
print('\nNeeds review mappings (%d):' % len(rows))
for row in rows[:30]:
    print('  scheme=%s, benchmark=%s, status=%s, source=%s' % (row[1], row[2], row[3], row[4]))

# Check the graph filter - when client filter is applied, what client_id is used?
# Let's test the graph API with client filter by name
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph?client=ARIJIT%20DE')
print('\nGraph with client=ARIJIT DE:')
data = r.json()
summary = data.get('summary', {})
for k, v in summary.items():
    print('  %s: %s' % (k, v))

# Check the folios returned for this client
for cluster in data.get('clusters', []):
    for f in cluster['folios']:
        if f['client_name'] == 'ARIJIT DE':
            print('  Folio: %s, benchmark=%s, performance=%s, comparison=%s' % (f['folio_number'], f['benchmark_name'], f['performance'], f['benchmark_comparison_status']))

# Check what the search suggestion uses
# The search is probably using the dashboard API clients list
# Let's check the dashboard API
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
data = r.json()
clients = data.get('clients', [])
for c in clients:
    if 'arijit' in c['name'].lower():
        print('\nDashboard client ARIJIT: id=%s, name=%s, folio_count=%s' % (c['id'], c['name'], c['folio_count']))

# Check if there's a search API
r = requests.get('http://127.0.0.1:8000/api/v1/search?q=arijit')
print('\nSearch API:')
print(r.status_code)
print(r.text[:500])

# Check the benchmark graph inspector for client filter
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph?client_id=43')
print('\nGraph with client_id=43:')
data = r.json()
summary = data.get('summary', {})
for k, v in summary.items():
    print('  %s: %s' % (k, v))

# Check how the graph filters by client
# Let's look at the benchmark_graph.py
conn.close()