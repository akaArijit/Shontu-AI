from mfd_dashboard.benchmark_mappings import list_benchmark_mappings
from mfd_dashboard.db.session import get_db
db = next(get_db())
result = list_benchmark_mappings(db)
count = 0
for item in result['mappings']:
    if item['review_status'] == 'needs_mapping':
        count += 1
        if count <= 20:
            print(f'{item["scheme_name"]}: {item["folio_count"]} folios, suggested={item["suggested_benchmark"]}, source={item["suggestion_source"]}')
print(f'Total unmapped: {count}')