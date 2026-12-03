import os
import json

previews_dir = 'C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/data/local/previews'
files = os.listdir(previews_dir)
print(f'Preview files: {len(files)}')

for f in files:
    path = os.path.join(previews_dir, f)
    size = os.path.getsize(path)
    if size > 1000000:
        print(f'  {f}: {size} bytes')

largest = max(files, key=lambda f: os.path.getsize(os.path.join(previews_dir, f)))
print(f'\nLargest: {largest} ({os.path.getsize(os.path.join(previews_dir, largest))} bytes)')

path = os.path.join(previews_dir, largest)
with open(path) as f:
    data = json.load(f)
print(f'Keys: {list(data.keys())}')
if 'folios' in data:
    print(f'Folios: {len(data["folios"])}')
if 'clients' in data:
    print(f'Clients: {len(data["clients"])}')
if 'portfolio' in data:
    print(f'Portfolio: {len(data["portfolio"])}')
if 'transactions' in data:
    print(f'Transactions: {len(data["transactions"])}')