content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()
idx = content.find('))}\n                  )}\n                </tbody>')
if idx >= 0:
    print('Found at:', idx)
    print(repr(content[idx:idx+100]))
else:
    print('Pattern not found')
    # Search for the exact line 1469 area
    lines = content.split('\n')
    for i, line in enumerate(lines[1465:1475], 1465):
        print(f'{i}: {repr(line)}')