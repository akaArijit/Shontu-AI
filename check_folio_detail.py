import requests

r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
data = r.json()
folios = data.get('folios', [])

# Find a real_comparison folio for Nifty 500 TRI
real_comps = [f for f in folios if f.get('comparison_type') == 'real_comparison' and f.get('benchmark_name') == 'Nifty 500 TRI']

for f in real_comps[:3]:
    print('Folio: {}'.format(f.get('folio_number')))
    print('  benchmark_name: "{}"'.format(f.get('benchmark_name')))
    print('  benchmark_status: {}'.format(f.get('benchmark_status')))
    print('  benchmark_comparison_status: {}'.format(f.get('benchmark_comparison_status')))
    print('  comparison_type: {}'.format(f.get('comparison_type')))
    print()