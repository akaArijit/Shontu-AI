import requests
import json

# Check the dashboard API for specific folios
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
result = r.json()
print('Total folios:', len(result['folios']))

# Check folios with Nifty 500 TRI
print('\nFolios with Nifty 500 TRI:')
for f in result['folios']:
    if f['benchmark_name'] == 'Nifty 500 TRI':
        print(f"  Folio: {f['folio_number']}, client: {f['client_name']}, status: {f['benchmark_comparison_status']}, tri_return: {f.get('benchmark_tri_return')}, tri_diff: {f.get('benchmark_tri_difference')}, note: {f.get('benchmark_comparison_note')}, folio_return: {f.get('folio_comparison_return')}")

# Check folios with Nifty 50 TRI
print('\nFolios with Nifty 50 TRI:')
for f in result['folios']:
    if f['benchmark_name'] == 'Nifty 50 TRI':
        print(f"  Folio: {f['folio_number']}, client: {f['client_name']}, status: {f['benchmark_comparison_status']}, tri_return: {f.get('benchmark_tri_return')}, tri_diff: {f.get('benchmark_tri_difference')}, note: {f.get('benchmark_comparison_note')}, folio_return: {f.get('folio_comparison_return')}")