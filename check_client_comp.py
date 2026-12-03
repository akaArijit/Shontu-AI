from mfd_dashboard.client_benchmark import get_client_benchmark_comparison
from mfd_dashboard.db.session import get_db
db = next(get_db())
result = get_client_benchmark_comparison(db)
print('Total clients:', result['summary']['total_clients'])
print('Clients with valuation:', result['summary']['clients_with_valuation'])
clients_with_val = [c for c in result['clients'] if c.get('benchmark_name')]
print('Clients with benchmark:', len(clients_with_val))
total_folios = sum(c.get('folio_count', 0) for c in clients_with_val)
print('Total folios in client comp:', total_folios)
for c in clients_with_val:
    if c['performance'] == 'not_available':
        print(f"  NOT_AVAILABLE: {c['client_name']} - {c['comparison_note']}")
    else:
        print(f"  {c['performance']}: {c['client_name']}")