import re
content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()
idx = content.find(')))}')
if idx >= 0:
    print('Found at:', idx)
    print(repr(content[idx:idx+100]))
else:
    print('Not found')
    # Search for similar patterns
    for m in re.finditer(r'\)\)\}', content):
        print(f'Found at {m.start()}: {repr(content[m.start():m.start()+50])}')