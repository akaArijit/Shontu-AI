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

# Try different variations for Nifty 50 Value 20
variations = [
    'NIFTY 50 VALUE 20',
    'NIFTY50 VALUE 20',
    'Nifty 50 Value 20',
    'NIFTY 50 VALUE20',
    'NIFTY 50 VALUE 20 TRI',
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