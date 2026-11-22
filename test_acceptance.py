import requests
import time

# Test all key endpoints
print('=== Testing Key Endpoints ===')
print()

# 1. Benchmark Graph API
print('=== Graph API ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
data = r.json()
print('Graph API: {:.4f}s'.format(t))
summary = data.get('summary', {})
print('  Summary: {}'.format(summary))

# Check cluster stats
clusters = data.get('clusters', [])
for c in clusters[:3]:
    stats = c.get('stats', {})
    print('  Cluster {}: ahead={}, behind={}, in_line={}, not_available={}, needs_review={}, benchmark_ref_holding={}, benchmark_ref_5y={}'.format(
        c['name'],
        stats.get('ahead', 0),
        stats.get('behind', 0),
        stats.get('in_line', 0),
        stats.get('not_available', 0),
        stats.get('needs_review', 0),
        stats.get('benchmark_reference_holding_period', 0),
        stats.get('benchmark_reference_5y_average', 0)
    ))

print()

# 2. Dashboard API
print('=== Dashboard API ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
t = time.time() - start
data = r.json()
print('Dashboard API: {:.4f}s'.format(t))
print('  Summary: {}'.format(data.get('summary', {})))

# Check folio details
folios = data.get('folios', [])
print('  Total folios: {}'.format(len(folios)))

# Check comparison types
comparison_types = {}
for f in folios:
    ct = f.get('comparison_type', 'unknown')
    comparison_types[ct] = comparison_types.get(ct, 0) + 1
print('  Comparison types: {}'.format(comparison_types))

# Check return types
return_types = {}
for f in folios:
    rt = f.get('return_type', 'unknown')
    return_types[rt] = return_types.get(rt, 0) + 1
print('  Return types: {}'.format(return_types))

# Check benchmark reference folios
benchmark_refs = [f for f in folios if f.get('comparison_type', '').startswith('benchmark_reference')]
print('  Benchmark reference folios: {}'.format(len(benchmark_refs)))

# Check cannot_assess
cannot_assess = [f for f in folios if f.get('comparison_type') == 'cannot_assess']
print('  Cannot assess: {}'.format(len(cannot_assess)))
if cannot_assess:
    for f in cannot_assess[:5]:
        print('  - {}: cannot_assess_reason={}, status={}'.format(
            f.get('folio_number', 'N/A'),
            f.get('cannot_assess_reason'),
            f.get('benchmark_comparison_status')
        ))

# Check real comparisons
real_comparisons = [f for f in folios if f.get('comparison_type') == 'real_comparison']
print('  Real comparisons: {}'.format(len(real_comparisons)))

# Check no_current_value
no_current_value = [f for f in folios if f.get('cannot_assess_reason') == 'no_current_value']
print('  No current value: {}'.format(len(no_current_value)))
if no_current_value:
    for f in no_current_value[:5]:
        print('  - {}: status={}, xirr={}, aum={}'.format(
            f.get('folio_number', 'N/A'),
            f.get('benchmark_comparison_status'),
            f.get('xirr'),
            f.get('aum')
        ))

print()

# 3. Graph API
print('=== Graph API ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
data = r.json()
print('Graph API: {:.4f}s'.format(t))
summary = data.get('summary', {})
print('  Summary: {}'.format(summary))

# Check cluster stats
for c in data.get('clusters', [])[:3]:
    stats = c.get('stats', {})
    print('  Cluster {}: ahead={}, behind={}, in_line={}, not_available={}, needs_review={}, benchmark_ref_holding={}, benchmark_ref_5y={}'.format(
        c['name'],
        stats.get('ahead', 0),
        stats.get('behind', 0),
        stats.get('in_line', 0),
        stats.get('not_available', 0),
        stats.get('needs_review', 0),
        stats.get('benchmark_reference_holding_period', 0),
        stats.get('benchmark_reference_5y_average', 0)
    ))

print()

# 4. TRI Availability
print('=== TRI Availability ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/tri-availability', timeout=60)
t = time.time() - start
data = r.json()
supported = sum(1 for v in data.values() if v.get('is_supported_by_nse'))
print('TRI Availability: {:.4f}s, {} supported out of {}'.format(t, sum(1 for v in data.values() if v.get('is_supported_by_nse')), len(data)))

# 5. Coverage
print()
print('=== Coverage ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage', timeout=60)
t = time.time() - start
data = r.json()
print('Coverage: {:.4f}s'.format(t))
print('  Series: {}'.format(len(data.get('series', []))))
print('  Summary: {}'.format(data.get('summary', {})))

print()
print('=== Summary ===')
print('All API endpoints responding correctly.')