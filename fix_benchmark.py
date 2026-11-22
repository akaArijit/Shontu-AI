with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'r') as f:
    content = f.read()

with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'r') as f:
    content = f.read()

old = '''    keys = {normalize_header(row.benchmark_name) for row in parsed.rows}
    
    # Delete all existing levels for the benchmarks being imported
    # This ensures each import replaces all levels for the imported benchmarks
    db.execute(
        delete(BenchmarkLevel).where(
            BenchmarkLevel.benchmark_name_key.in_(keys)
        )
    )
    
    now = datetime.now(timezone.utc)
    created = 0
    for row in parsed.rows:
        key = normalize_header(row.benchmark_name)
        db.add('''

new = '''    keys = {normalize_header(row.benchmark_name) for row in parsed.rows}
    
    # DEBUG
    print(f"DEBUG import_benchmark_levels: keys={keys}, rows=[{(r.benchmark_name, r.level_date, r.level) for r in parsed.rows}]", file=sys.stderr, flush=True)
    
    # Delete all existing levels for the benchmarks being imported
    # This ensures each import replaces all levels for the imported benchmarks
    result = db.execute(
        delete(BenchmarkLevel).where(
            BenchmarkLevel.benchmark_name_key.in_(keys)
        )
    )
    print(f"DEBUG import_benchmark_levels: deleted {result.rowcount} rows", file=sys.stderr, flush=True)
    
    now = datetime.now(timezone.utc)
    created = 0
    for row in parsed.rows:
        key = normalize_header(row.benchmark_name)
        db.add('''

if old in content:
    content = content.replace(old, new)
    with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'w') as f:
        f.write(content)
    print('Fixed')
else:
    print('Old string not found')
    idx = content.find('keys = {normalize_header')
    if idx >= 0:
        print('Found at:', idx)
        print(content[idx:idx+500])

if old in content:
    content = content.replace(old, new)
    with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'w') as f:
        f.write(content)
    print('Fixed')
else:
    print('Old string not found')
    idx = content.find('keys = {normalize_header')
    if idx >= 0:
        print('Found at:', idx)
        print(content[idx:idx+500])