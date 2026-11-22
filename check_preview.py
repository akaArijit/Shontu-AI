import requests
import json

# Check the plan/preview
r = requests.post('http://127.0.0.1:8000/api/v1/imports/preview', files={
    'clients_file': open('samples/investwell_demo/demo_client_details.xlsx', 'rb'),
    'folios_file': open('samples/investwell_demo/demo_folios.xlsx', 'rb'),
    'portfolio_file': open('samples/investwell_demo/demo_portfolio_valuation.xlsx', 'rb'),
    'transactions_file': open('samples/investwell_demo/demo_transactions.xlsx', 'rb'),
})
result = r.json()
print('Import ID:', result['import_id'])

# Check transactions in preview
for t in result.get('transactions', []):
    print(f"Transaction: folio_ref={t.get('folio_ref')}, client_ref={t.get('client_ref')}, scheme_key={t.get('scheme_key')}, folio_number={t.get('source_folio_number')}, scheme={t.get('source_scheme_name')}")

# Check folios in preview
for f in result.get('folios', []):
    print(f"Folio: client_ref={f.get('client_ref')}, scheme_key={f.get('scheme_key')}, folio_number={f.get('folio_number')}")