with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'r') as f:
    content = f.read()

target = '        )\n\n    now = datetime.now(timezone.utc)'

idx = content.find(target)
if idx >= 0:
    debug_code = '''    # DEBUG
    print(f"DEBUG import_benchmark_levels: keys={keys}, rows=[{(r.benchmark_name, r.level_date, r.level) for r in parsed.rows}]", file=sys.stderr, flush=True)

    # Delete all existing levels for the benchmarks being imported
    # This ensures each import replaces all levels for the imported benchmarks
    result = db.execute(
        delete(BenchmarkLevel).where(
            BenchmarkLevel.benchmark_name_key.in_(keys)
        )
    )
    print(f"DEBUG import_benchmark_levels: deleted {result.rowcount} rows", file=sys.stderr, flush=True)

    now = datetime.now(timezone.utc)'''
    content = content[:idx] + debug_code + content[idx + len('        )\n\n    now = datetime.now(timezone.utc)'):]
    with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'w') as f:
        f.write(content)
    print('Fixed')
else:
    print('Target pattern not found')
    idx = content.find('keys = {normalize_header')
    if idx >= 0:
        print('Found at:', idx)
        print(repr(content[idx:idx+500]))