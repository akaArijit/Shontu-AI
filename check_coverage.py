import requests
import json

# Check benchmark coverage
r = requests.get('http://127.0.0.1:8000/api/v1/benchmarks/coverage')
result = r.json()
print('Coverage summary:', json.dumps(result['summary'], indent=2))
print()
for s in result['series'][:15]:
    print(f'  {s["benchmark_name"]}: {s["coverage_status"]}, schemes={s["scheme_count"]}, folios={s["folio_count"]}, required={s["required_date_count"]}, available={s["available_date_count"]}, missing={s["missing_date_count"]}')