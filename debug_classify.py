import requests

r = requests.get('http://127.0.0.1:8000/api/v1/dashboard', timeout=60)
data = r.json()
folios = data.get('folios', [])

# Check real_comparison folios with more detail
real_comparisons = [f for f in folios if f.get('comparison_type') == 'real_comparison']
print('Real comparisons: {}'.format(len(real_comparisons)))

for f in real_comparisons[:5]:
    print('  folio: {}'.format(f.get('folio_number')))
    print('    comparison_type: {}'.format(f.get('comparison_type')))
    print('    return_type: {}'.format(f.get('return_type')))
    print('    return_source: {}'.format(f.get('return_source')))
    print('    cannot_assess_reason: {}'.format(f.get('cannot_assess_reason')))
    print('    benchmark_comparison_status: {}'.format(f.get('benchmark_comparison_status')))
    print('    xirr: {}'.format(f.get('xirr')))
    print('    absolute_return: {}'.format(f.get('absolute_return')))
    print('    aum: {}'.format(f.get('aum')))
    print('    benchmark_return: {}'.format(f.get('benchmark_return')))
    print('    benchmark_return_type: {}'.format(f.get('benchmark_return_type')))
    print('    folio_comparison_return: {}'.format(f.get('folio_comparison_return')))
    print('    benchmark_difference: {}'.format(f.get('benchmark_difference')))
    print('    benchmark_comparison_method: {}'.format(f.get('benchmark_comparison_method')))
    print('    holding_period: {}'.format(f.get('holding_period')))
    print('    first_investment_date: {}'.format(f.get('first_investment_date')))
    print('    value_date: {}'.format(f.get('value_date')))
    print()

# Check a few benchmark reference folios
benchmark_refs = [f for f in folios if f.get('comparison_type', '').startswith('benchmark_reference')]
print('Benchmark reference folios: {}'.format(len(benchmark_refs)))
for f in benchmark_refs[:3]:
    print('  folio: {}, ct: {}, rt: {}, rs: {}, status: {}, bm_return: {}, bm_type: {}'.format(
        f.get('folio_number'),
        f.get('comparison_type'),
        f.get('return_type'),
        f.get('return_source'),
        f.get('benchmark_comparison_status'),
        f.get('benchmark_return'),
        f.get('benchmark_return_type')
    ))

# Check cannot_assess folios
cannot_assess = [f for f in folios if f.get('comparison_type') == 'cannot_assess']
print('Cannot assess folios: {}'.format(len(cannot_assess)))
for f in cannot_assess[:5]:
    print('  folio: {}, car: {}, status: {}, aum: {}, xirr: {}'.format(
        f.get('folio_number'),
        f.get('cannot_assess_reason'),
        f.get('benchmark_comparison_status'),
        f.get('aum'),
        f.get('xirr')
    ))