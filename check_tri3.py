import requests
import json

# Test the correct TRI refresh endpoint
r = requests.post('http://127.0.0.1:8000/api/v1/benchmarks/levels/refresh')
print('TRI refresh response:', r.status_code, r.json())

# Check tri-availability
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/tri-availability')
result = r.json()
print('\nTRI availability:', json.dumps(result, indent=2))