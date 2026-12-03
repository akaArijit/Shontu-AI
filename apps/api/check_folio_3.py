import requests
import json

url = 'http://127.0.0.1:8000/api/v1/benchmark-graph'
response = requests.get(url, timeout=60)
data = response.json()

# Search for the third folio more broadly
for cluster in data.get('clusters', []):
    for folio in cluster.get('folios', []):
        fn = folio.get('folio_number', '')
        if '1001556411' in fn:
            print(f'FOUND in cluster: {cluster["name"]}')
            print(json.dumps(folio, indent=2))