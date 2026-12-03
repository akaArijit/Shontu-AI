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
        for cluster in data.get('clusters', []):
            for folio in cluster.get('folios', []):
                if folio.get('folio_number') == "'1001556411":
                    print(f'FOUND in cluster: {cluster["name"]}')
                    print(json.dumps(folio, indent=2))
                    break
    else:
        print(f'Error: {response.text}')
except Exception as e:
    print(f'Error: {e}')