import requests
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-mappings', 
                 headers={'X-API-Key': 'mfd_local_dev_key_12345678901234567890123456789012'},
                 timeout=30)
print('Status:', r.status_code)
data = r.json()
print('Mappings count:', len(data.get('mappings', [])))
for m in data.get('mappings', [])[:10]:
    print(f'  Scheme: {m["scheme_name"]}, Status: {m["review_status"]}, Benchmark: {m["benchmark_name"]}, Suggested: {m["suggested_benchmark"]}, Folios: {m["folio_count"]}')