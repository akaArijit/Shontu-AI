import yaml
with open('config/benchmark_mapping.yaml', 'r', encoding='utf-8') as f:
    data = yaml.safe_load(f)
benchmarks = data.get('benchmarks', [])
unique_names = set()
for b in benchmarks:
    name = b.get('name')
    if name:
        unique_names.add(name)
print(f'Unique benchmark names with keyword rules: {len(unique_names)}')
for name in sorted(unique_names):
    print(f'  {name}')