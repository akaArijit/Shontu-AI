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

# More variations
variations = [
    'NIFTY 50 HYBRID COMPOSITE DEBT 65 35',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65-35 INDEX',
    'NIFTY 50 HYBRID 65 35',
    'NIFTY 50 HYBRID 65:35',
    'NIFTY 50 HYBRID 65-35',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65 35 TRI',
    'NIFTY 50 HYBRID 65 35 TRI',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65:35 INDEX',
    'NIFTY 50 HYBRID COMPOSITE DEBT 65-35 INDEX',
]

# Also check similar hybrid indices that we know work
known_working = [
    'NIFTY 50',
    'NIFTY 500',
    'NIFTY BANK',
    'NIFTY IT',
    'NIFTY PHARMA',
    'NIFTY FMCG',
    'NIFTY AUTO',
    'NIFTY METAL',
    'NIFTY PSU',
    'NIFTY PRIVATE BANK',
    'NIFTY PSU BANK',
    'NIFTY FINANCIAL SERVICES',
    'NIFTY HEALTHCARE',
    'NIFTY MEDIA',
    'NIFTY REALTY',
    'NIFTY INFRASTRUCTURE',
    'NIFTY ENERGY',
    'NIFTY COMMODITIES',
    'NIFTY CONSUMPTION',
    'NIFTY MNC',
    'NIFTY INDIA DEFENCE',
    'NIFTY INDIA MANUFACTURING',
    'NIFTY INDIA TOURISM',
    'NIFTY CAPITAL GOODS',
    'NIFTY SERVICES SECTOR',
    'NIFTY ESG',
    'NIFTY 100 EQUAL WEIGHT',
    'NIFTY 50 EQUAL WEIGHT',
    'NIFTY 500 EQUAL WEIGHT',
    'NIFTY 50 VALUE 20',
    'NIFTY ALPHA 50',
    'NIFTY HIGH BETA 50',
    'NIFTY LOW VOLATILITY 50',
    'NIFTY 100 LOW VOLATILITY 30',
    'NIFTY 100 QUALITY 30',
    'NIFTY 200',
    'NIFTY DIVIDEND OPPORTUNITIES 50',
    'NIFTY HIGH DIVIDEND YIELD 15',
    'NIFTY GROWTH SECTORS 15',
    'NIFTY ALPHA LOW VOLATILITY 30',
    'NIFTY ALPHA QUALITY LOW VOLATILITY 30',
    'NIFTY ALPHA QUALITY VALUE LOW VOLATILITY 30',
    'NIFTY QUALITY LOW VOLATILITY 30',
    'NIFTY 100 LOW VOLATILITY 30',
    'NIFTY 100 QUALITY 30',
    'NIFTY 50 ARBITRAGE',
    'CRISIL HYBRID 35+65',
    'CRISIL SHORT TERM BOND INDEX',
    'CRISIL LIQUID FUND INDEX',
]

print("=== Testing variations ===")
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
    print(f'{name}: {len(data)} rows')
    if data:
        print(f'  First: {data[0]}')

print("\n=== Checking known working ===")
for name in known_working:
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
    if data:
        print(f'{name}: {len(data)} rows - WORKS!')