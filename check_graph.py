import requests
import time

print('=== Graph API ===')
start = time.time()
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph', timeout=60)
t = time.time() - start
data = r.json()
print('Graph API: {:.4f}s'.format(t))
summary = data.get('summary', {})
print('Summary: {}'.format(summary))

# Check cluster stats
for c in data.get('clusters', [])[:5]:
    stats = c.get('stats', {})
    print('  Cluster {}: ahead={}, behind={}, in_line={}, not_available={}, needs_review={}, benchmark_ref_holding={}, benchmark_ref_5y={}, real_comparisons={}'.format(
        c['name'],
        stats.get('ahead', 0),
        stats.get('behind', 0),
        stats.get('in_line', 0),
        stats.get('not_available', 0),
        stats.get('needs_review', 0),
        stats.get('benchmark_reference_holding_period', 0),
        stats.get('benchmark_reference_5y_average', 0),
        stats.get('real_comparisons', 0) if 'real_comparisons' in stats else 'N/A'
    ))