import requests

r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
data = r.json()
folios = data.get('folios', [])

# Check the 247 real_comparison folios - what benchmarks do they have?
real_comps = [f for f in folios if f.get('comparison_type') == 'real_comparison']
benchmarks = {}
for f in real_comps:
    bm = f.get('benchmark_name')
    benchmarks[bm] = benchmarks.get(bm, 0) + 1
print('Benchmarks for real_comparison folios:')
for bm, cnt in sorted(benchmarks.items(), key=lambda x: -x[1]):
    print('  {}: {}'.format(bm, cnt))

# Check TRI availability for these benchmarks
r2 = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/tri-availability', timeout=60)
tri = r2.json()
print('\nTRI availability for these benchmarks:')
for bm in benchmarks:
    if bm in tri:
        print('  {}: supported={}, levels={}'.format(bm, tri[bm].get('is_supported_by_nse'), tri[bm].get('level_count')))
    else:
        print('  {}: NOT FOUND in TRI availability'.format(bm))

# Check TRI levels for a specific benchmark
print('\nChecking benchmark levels for Nifty 500 TRI:')
r3 = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels', timeout=60)
levels = r3.json()
for s in levels.get('series', []):
    if s.get('name') == 'Nifty 500 TRI':
        print('  level_count:', s.get('level_count'))
        print('  date_range:', s.get('date_range'))
        break

# Check first investment dates for real_comparison folios
print('\nFirst investment dates for real_comparison folios:')
fid_dates = {}
for f in real_comps:
    fid = f.get('first_investment_date')
    fid_dates[fid] = fid_dates.get(fid, 0) + 1
for fid, cnt in sorted(fid_dates.items()):
    print('  {}: {}'.format(fid, cnt))

# Check valuation date
print('\nValuation date:', data.get('meta', {}).get('valuation_date'))