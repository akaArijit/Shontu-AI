import requests
import os

url = 'http://127.0.0.1:8000/api/v1/imports/preview'
headers = {'X-API-Key': 'mfd_local_dev_OkljCwVHSor94RiR-C6MxqbZGBg2-TJbrMO2pjfayhxOBZWR11ENJOKonKYNbaFz'}

base_path = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\samples\investwell_demo'
files = {
    'clients_file': ('demo_client_details.xlsx', open(os.path.join(base_path, 'demo_client_details.xlsx'), 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
    'folios_file': ('demo_folios.xlsx', open(os.path.join(base_path, 'demo_folios.xlsx'), 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
    'portfolio_file': ('demo_portfolio_valuation.xlsx', open(os.path.join(base_path, 'demo_portfolio_valuation.xlsx'), 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
    'transactions_file': ('demo_transactions.xlsx', open(os.path.join(base_path, 'demo_transactions.xlsx'), 'rb'), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
}

response = requests.post(url, headers=headers, files=files)
print('Status:', response.status_code)
if response.status_code == 200:
    data = response.json()
    print('import_id:', data.get('import_id', 'NOT FOUND'))
    print('can_confirm:', data.get('can_confirm', 'NOT FOUND'))
    print('counts:', data.get('counts', {}))
    issues = data.get('issues', [])
    print('Total issues:', len(issues))
    for issue in issues:
        print('  ', issue)
else:
    print('Error:', response.text)