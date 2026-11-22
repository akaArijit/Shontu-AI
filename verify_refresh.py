import requests
import json

# Test the TRI refresh endpoint
r = requests.post('http://127.0.0.1:8000/api/v1/benchmarks/levels/refresh', json={"years": 10})
print('TRI refresh response:', r.status_code)
if r.status_code == 200:
    result = r.json()
    print(json.dumps(result, indent=2))
else:
    print(r.text)