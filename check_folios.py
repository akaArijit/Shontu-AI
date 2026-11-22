import requests

r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
data = r.json()
folios = data.get('folios', [])
for f in folios[:10]:
    print('folio: {}, ct: {}, rt: {}, rs: {}, car: {}, status: {}, xirr: {}, aum: {}'.format(
        f.get("folio_number"),
        f.get("comparison_type"),
        f.get("return_type"),
        f.get("return_source"),
        f.get("cannot_assess_reason"),
        f.get("benchmark_comparison_status"),
        f.get("xirr"),
        f.get("aum")
    ))

# Count comparison types
comparison_types = {}
for f in folios:
    ct = f.get('comparison_type', 'unknown')
    comparison_types[ct] = comparison_types.get(ct, 0) + 1
print('Comparison types:', comparison_types)