import os
import json

previews_dir = 'C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/data/local/previews'
files = os.listdir(previews_dir)

for f in files:
    path = os.path.join(previews_dir, f)
    size = os.path.getsize(path)
    if size > 5000000:
        print(f'{f}: {size} bytes')

for f in files[:15]:
    path = os.path.join(previews_dir, f)
    with open(path) as f:
        data = json.load(f)
    if 'folios' in data:
        print(f'{f}: {len(data["folios"])} folios')