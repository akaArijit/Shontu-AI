import requests
import json

session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json, text/javascript, */*; q=0.01',
    'X-Requested-With': 'XMLHttpRequest',
    'Referer': 'https://www.niftyindices.com/reports/historical-data',
    'Content-Type': 'application/json; charset=utf-8',
})

url = 'https://www.niftyindices.com/BackPage/getTotalReturnIndexString'

variations = [
    'NIFTY 50 HYBRID COMPOSITE DEBT 65:35',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65-35',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65 35',
    'NIFTY 50 HYBRID 65:35',
    'NIFTY 50 HYBRID 65-35',
    'NIFTY 50 HYBRID 65 35',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65 35 INDEX',
    'NIFTY 50 HYBRID 65:35 INDEX',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65:35 INDEX',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65-35 INDEX',
]

for name in variations:
    payload = {
        'cinfo': json.dumps({
            'name': name,
            'indexName': name,
            'startDate': '11/27/2025',
            'endDate': '11/27/2026',
        })
    }
    response = session.post(url, json=payload, timeout=30)
    data = response.json()
    print(f'{name}: {len(data)} rows - {data[:2] if data else "empty"}')