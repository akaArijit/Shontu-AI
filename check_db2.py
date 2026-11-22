import requests
import json

# Check benchmark levels for specific benchmarks
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels')
result = r.json()
print('Total benchmarks with TRI data:', result['total_benchmarks'])
print('Total levels:', result['total_levels'])
print()

# Check specific benchmarks
for s in result['summaries']:
    if 'Nifty 50' in s['benchmark_name'] or 'Nifty 500' in s['benchmark_name'] or 'Smallcap' in s['benchmark_name'] or 'CRISIL' in s['benchmark_name'] or 'BSE' in s['benchmark_name']:
        print(f'  {s["benchmark_name"]}: {s["level_count"]} levels ({s["first_date"]} to {s["last_date"]})')

# Check total count
print()
print('Total unique benchmarks:', len(result['summaries']))