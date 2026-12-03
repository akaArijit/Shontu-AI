import requests
import json

url = 'http://127.0.0.1:8000/api/v1/benchmark-graph'
print('Calling API...')
try:
    response = requests.get(url, timeout=60)
    print(f'Status: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print('API Response received')
        
        folios_to_find = [
            ("'24967331/49", "ICICI Pru Balanced Advantage Fund Reg (G)"),
            ("'24967376/11", "ICICI Pru Balanced Advantage Fund Reg (G)"),
            ("'1001556411", "Mahindra Manulife Ultra Short Term Fund Reg (G)")
        ]
        
        for folio_num, scheme_name in folios_to_find:
            print(f"\n{'='*60}")
            print(f"SEARCHING: {folio_num} - {scheme_name}")
            print(f"{'='*60}")
            found = False
            for cluster in data.get('clusters', []):
                for folio in cluster.get('folios', []):
                    if folio.get('folio_number') == folio_num and folio.get('scheme_name') == scheme_name:
                        print(f'FOUND in cluster: {cluster["name"]}')
                        print(json.dumps(folio, indent=2))
                        found = True
                        break
                if found:
                    break
            if not found:
                print("NOT FOUND")
except Exception as e:
    print(f'Error: {e}')