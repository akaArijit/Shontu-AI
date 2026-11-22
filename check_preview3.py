import requests
import json

r = requests.post('http://127.0.0.1:8000/api/v1/imports/preview', files={
    'clients_file': open('samples/investwell_demo/demo_client_details.xlsx', 'rb'),
    'folios_file': open('samples/investwell_demo/demo_folios.xlsx', 'rb'),
    'portfolio_file': open('samples/investwell_demo/demo_portfolio_valuation.xlsx', 'rb'),
    'transactions_file': open('samples/investwell_demo/demo_transactions.xlsx', 'rb'),
})
result = r.json()
print('Import ID:', result['import_id'])
print('Transaction count:', len(result.get('transactions', [])))
print('Folio count:', len(result.get('folios', [])))
print('Scheme count:', len(result.get('schemes', [])))
print('Counts:', json.dumps(result.get('counts', {}), indent=2))

# Check first few transactions
for i, t in enumerate(result.get('transactions', [])[:5]):
    print(f"Transaction {i}: {json.dumps(t, indent=2)}")

# Check first few folios
for i, f in enumerate(result.get('folios', [])[:5]):
    print(f"Folio {i}: {json.dumps(f, indent=2)}")