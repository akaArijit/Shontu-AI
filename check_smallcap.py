import requests
r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
result = r.json()
for c in result['clusters']:
    if 'smallcap 50' in c['name'].lower():
        print(f'ID: {c["id"]}, Name: {c["name"]}, Normalized: {c["normalized_name"]}, Level Count: {c["level_count"]}, Folios: {c["stats"]["folio_count"]}')