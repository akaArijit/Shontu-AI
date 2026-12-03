import requests
import json

url = 'http://localhost:8000/api/v1/benchmarks/levels/refresh'
params = {
    'years': 10,
    'benchmark_names': [
        'CRISIL Hybrid 35+65',
        'Nifty Manufacturing TRI',
        'Nifty 50 Value 20 TRI'
    ]
}

print('Starting targeted TRI refresh for 3 benchmarks...')
print(f'POST {url}')
print(f'Params: benchmark_names={params["benchmark_names"]}, years={params["years"]}')

try:
    response = requests.post(url, params=params, timeout=300)
    print(f'\nStatus: {response.status_code}')
    result = response.json()
    print(json.dumps(result, indent=2, default=str))
except Exception as e:
    print(f'Error: {e}')