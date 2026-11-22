with open('apps/api/src/mfd_dashboard/benchmark_data.py', 'r') as f:
    content = f.read()

# Find the import_benchmark_levels function and add debug prints after the keys line
target = 'keys = {normalize_header(row.benchmark_name) for row in parsed.rows}\n    \n    # Delete all existing levels for the benchmarks being imported\n    # This ensures each import replaces all levels for the imported benchmarks\n    db.execute('

if target in content:
    # Insert debug prints after the db.execute block
    insert_after = content.find('        )')  # Find the closing of db.execute
    # Find the third closing paren of db.execute
    idx = content.find('        )\n\n    now = datetime.now(timezone.utc)')
    if idx >= 0:
        # Insert debug prints before 'now = datetime.now'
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