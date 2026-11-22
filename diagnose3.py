import sqlite3
conn = sqlite3.connect('data/local/mfd.sqlite3')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check benchmark levels for Nifty 500 TRI
print('=== NIFTY 500 TRI BENCHMARK LEVELS ===')
c.execute('''
    SELECT COUNT(*), MIN(level_date), MAX(level_date)
    FROM benchmark_levels
    WHERE benchmark_name = 'Nifty 500 TRI'
''')
row = c.fetchone()
print(f'  Level count: {row[0]}, Min date: {row[1]}, Max date: {row[2]}')

# Folios with valuation date
print('\n=== FOLIOS VALUATION DATE ===')
c.execute('SELECT COUNT(*) FROM folios WHERE value_date IS NOT NULL')
print(f'Folios with value_date: {c.fetchone()[0]}')

# Check benchmark levels for all benchmarks used by folios
print('\n=== BENCHMARK LEVELS COVERAGE ===')
c.execute('''
    SELECT sb.benchmark_name, COUNT(DISTINCT f.id) as folio_count,
           COUNT(bl.id) as level_count,
           MIN(bl.level_date) as min_date,
           MAX(bl.level_date) as max_date
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    LEFT JOIN benchmark_levels bl ON sb.benchmark_name = bl.benchmark_name
    GROUP BY sb.benchmark_name
    ORDER BY folio_count DESC
    LIMIT 20
''')
for row in c.fetchall():
    print(f'  {row[0]}: folios={row[1]}, levels={row[2]}, date_range={row[3]} to {row[4]}')

# Check the specific Nifty 500 TRI folios that have transactions
print('\n=== NIFTY 500 TRI FOLIOS WITH TRANSACTIONS ===')
c.execute('''
    SELECT f.id, f.folio_number, f.first_investment_date, f.value_date, f.aum,
           f.client_id
    FROM folios f
    JOIN schemes s ON f.scheme_id = s.id
    JOIN scheme_benchmarks sb ON s.id = sb.scheme_id
    WHERE sb.benchmark_name = 'Nifty 500 TRI'
      AND f.id IN (SELECT DISTINCT folio_id FROM transactions WHERE folio_id IS NOT NULL)
''')
rows = c.fetchall()
print(f'Nifty 500 TRI folios WITH transactions: {len(rows)}')
for row in rows[:20]:
    print(f'  folio={row[1]}, first_inv={row[2]}, value_date={row[3]}, aum={row[4]}, client_id={row[5]}')

# Check graph API response
print('\n=== CHECKING GRAPH API ===')
# Let's see what the graph API returns by calling it
import requests
try:
    r = requests.get('http://127.0.0.1:8000/api/benchmark-graph')
    data = r.json()
    summary = data.get('summary', {})
    print(f'Graph summary: benchmarks={summary.get("benchmarks")}, folios={summary.get("folios")}, ahead={summary.get("ahead")}, behind={summary.get("behind")}, in_line={summary.get("in_line")}, not_available={summary.get("not_available")}, needs_review={summary.get("needs_review")}')
    
    # Check Nifty 500 TRI cluster
    for cluster in data.get('clusters', []):
        if cluster['name'] == 'Nifty 500 TRI':
            stats = cluster['stats']
            print(f'\nNifty 500 TRI cluster stats:')
            print(f'  folio_count={stats.get("folio_count")}')
            print(f'  ahead={stats.get("ahead")}, behind={stats.get("behind")}, in_line={stats.get("in_line")}')
            print(f'  available={stats.get("available")}, not_available={stats.get("not_available")}, needs_review={stats.get("needs_review")}')
            print(f'  avg_difference={stats.get("average_difference")}')
            print(f'  avg_folio_return={stats.get("average_folio_return")}')
            print(f'  avg_benchmark_return={stats.get("average_benchmark_return")}')
            print(f'  benchmark_tri_return={stats.get("benchmark_tri_return")}')
            print(f'  benchmark_return_difference={stats.get("benchmark_return_difference")}')
            print(f'  tri_excluded_count={stats.get("tri_excluded_count")}')
            
            # Check first few folios in this cluster
            print(f'  First 5 folios:')
            for f in cluster['folios'][:5]:
                print(f'    folio={f["folio_number"]}, client={f["client_name"]}, aum={f["aum"]}, xirr={f["xirr"]}, benchmark_xirr={f["benchmark_xirr"]}, folio_comparison_return={f["folio_comparison_return"]}, benchmark_difference={f["benchmark_difference"]}, benchmark_comparison_status={f["benchmark_comparison_status"]}, performance={f["performance"]}')
            break
except Exception as e:
    print(f'Error calling graph API: {e}')

conn.close()