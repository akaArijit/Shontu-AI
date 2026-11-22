import requests
import time
import subprocess

print('Restarting API...')
subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], capture_output=True)
time.sleep(3)
subprocess.Popen(['.venv\\Scripts\\python.exe', '-m', 'uvicorn', 'mfd_dashboard.main:app', '--app-dir', 'apps/api/src', '--host', '127.0.0.1', '--port', '8000'], cwd='C:\\Users\\ariji\\Desktop\\Shontu AI\\mfd-dashboard')
time.sleep(4)

print('=== 1. Diagnostic endpoint (first call) ===')
r = requests.get('http://127.0.0.1:8000/api/v1/debug/benchmark-levels-diagnostic')
data = r.json()
print('  connection_id_hash: {}'.format(data['connection_id_hash']))
print('  raw_query row_count: {}'.format(data['raw_query']['row_count']))
print('  load_benchmark_levels result_count: {}'.format(data['load_benchmark_levels']['result_count']))

print('\n=== 2. Dashboard ===')
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
data = r.json()
folios = data.get('folios', [])
real_comps = [f for f in folios if f.get('comparison_type') == 'real_comparison' and f.get('benchmark_name') == 'Nifty Midcap 150 TRI']
print('  Real comparisons: {}'.format(len(real_comps)))
if real_comps:
    f = real_comps[0]
    print('  Status: {}'.format(f.get('benchmark_comparison_status')))

print('\n=== 3. Diagnostic (after dashboard) ===')
r = requests.get('http://127.0.0.1:8000/api/v1/debug/benchmark-levels-diagnostic')
data = r.json()
print('  connection_id_hash: {}'.format(data['connection_id_hash']))
print('  load_benchmark_levels result_count: {}'.format(data['load_benchmark_levels']['result_count']))

print('\n=== 4. Graph ===')
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
data = r.json()
print('  Summary: {}'.format(data.get('summary')))

print('\n=== 5. Diagnostic (after graph) ===')
r = requests.get('http://127.0.0.1:8000/api/v1/debug/benchmark-levels-diagnostic')
data = r.json()
print('  connection_id_hash: {}'.format(data['connection_id_hash']))
print('  load_benchmark_levels result_count: {}'.format(data['load_benchmark_levels']['result_count']))