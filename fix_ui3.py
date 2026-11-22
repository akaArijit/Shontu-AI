with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'r') as f:
    content = f.read()

# Find and fix the double fragment issue
old = '''        <>
                  <>
          <section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">'''

new = '''        <>
          <section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">'''

if old in content:
    content = content.replace(old, new)
    with open('apps/web/src/components/BenchmarkGraphClient.tsx', 'w') as f:
        f.write(content)
    print('Fixed')
else:
    print('Old string not found')
    idx = content.find('<section className="panel mb-4 px-4 py-3 text-xs text-parchment-400">')
    if idx >= 0:
        print('Found at:', idx)
        print(content[idx:idx+200])