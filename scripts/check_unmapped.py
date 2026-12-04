import requests
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings', 
                 headers={'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012'},
                 timeout=30)
data = r.json()
for m in data.get('mappings', []):
    if m['review_status'] == 'needs_mapping':
        print(f'Scheme: {m["scheme_name"]}, Scheme ID: {m["scheme_id"]}, Suggested: {m["suggested_benchmark"]}, Folios: {m["folio_count"]}')