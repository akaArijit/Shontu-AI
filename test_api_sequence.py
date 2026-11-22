import requests
import time
import subprocess

print('Restarting API...')
subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], capture_output=True)
time.sleep(3)
subprocess.Popen(['.venv\\Scripts\\python.exe', '-m', 'uvicorn', 'mfd_dashboard.main:app', '--app-dir', 'apps/api/src', '--host', '127.0.0.1', '--port', '8000'], cwd='C:\\Users\\ariji\\Desktop\\Shontu AI\\mfd-dashboard')
time.sleep(4)

print('=== Testing API endpoints in sequence ===')

# 1. Call levels endpoint FIRST
print('\n1. GET /api/v1/benchmarks/levels')
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/levels')
data = r.json()
print('  Status: {}, Summaries: {}, Total levels: {}'.format(r.status_code, len(data.get('summaries', [])), data.get('total_levels')))

# 2. Call dashboard
print('\n2. GET /api/v1/dashboard')
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
data = r.json()
folios = data.get('folios', [])
real_comps = [f for f in folios if f.get('comparison_type') == 'real_comparison' and f.get('benchmark_name') == 'Nifty Midcap 150 TRI']
print('  Real comparisons (Nifty Midcap 150 TRI): {}'.format(len(real_comps)))
if real_comps:
    f = real_comps[0]
    print('  Status: {}'.format(f.get('benchmark_comparison_status')))
    print('  Benchmark return: {}'.format(f.get('benchmark_return')))

# 3. Call graph
print('\n3. GET /api/v1/benchmark-graph')
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
data = r.json()
print('  Summary: {}'.format(data.get('summary')))

# 4. Call dashboard AGAIN
print('\n4. GET /api/v1/dashboard (second call)')
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
data = r.json()
folios = data.get('folios', [])
real_comps = [f for f in folios if f.get('comparison_type') == 'real_comparison' and f.get('benchmark_name') == 'Nifty Midcap 150 TRI']
print('  Real comparisons (Nifty Midcap 150 TRI): {}'.format(len(real_comps)))
if real_comps:
    f = real_comps[0]
    print('  Status: {}'.format(f.get('benchmark_comparison_status')))
    print('  Benchmark return: {}'.format(f.get('benchmark_return')))