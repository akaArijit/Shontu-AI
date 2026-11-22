import requests
r = requests.get('http://127.0.0.1:8000/api/v1/dashboard')
data = r.json()
folios = data.get('folios', [])
print('Total folios in dashboard:', len(folios))

# Find Nifty 500 TRI folios
nifty500_folios = [f for f in folios if f.get('benchmark_name') == 'Nifty 500 TRI']
print('\nNifty 500 TRI folios in dashboard:', len(nifty500_folios))

# Check first 10
for f in nifty500_folios[:10]:
    print('  folio:', f['folio_number'], 'scheme:', f['scheme_name'], 'benchmark:', f['benchmark_name'], 'status:', f['benchmark_comparison_status'], 'xirr:', f['xirr'], 'folio_comparison_return:', f['folio_comparison_return'], 'benchmark_return:', f['benchmark_return'], 'benchmark_difference:', f['benchmark_difference'])

# Check specific folio numbers
print('\n=== Checking for folio 1000322442 ===')
for f in folios:
    if '1000322442' in str(f['folio_number']):
        print('  Found:', f['folio_number'], f['scheme_name'], f['benchmark_name'], f['benchmark_comparison_status'])