import requests

r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
data = r.json()
folios = data.get('folios', [])

# Check real_comparison folios
real_comparisons = [f for f in folios if f.get('comparison_type') == 'real_comparison']
print('Real comparisons: {}'.format(len(real_comparisons)))

for f in real_comparisons[:20]:
    print('  folio: {}, status: {}, diff: {}, xirr: {}, aum: {}, perf: {}'.format(
        f.get('folio_number'),
        f.get('benchmark_comparison_status'),
        f.get('benchmark_difference'),
        f.get('xirr'),
        f.get('aum'),
        f.get('performance') if 'performance' in f else 'N/A'
    ))

# Check performance values
perf_counts = {}
for f in real_comparisons:
    perf = 'unknown'
    status = f.get('benchmark_comparison_status')
    diff = f.get('benchmark_difference')
    if status in ['mapping_missing', 'mapping_needs_review', 'levels_missing']:
        perf = 'needs_review'
    elif status != 'available' or diff is None:
        perf = 'not_available'
    elif diff > 0:
        perf = 'ahead'
    elif diff < 0:
        perf = 'behind'
    else:
        perf = 'in_line'
    perf_counts[perf] = perf_counts.get(perf, 0) + 1

print('Performance counts for real_comparison:', perf_counts)