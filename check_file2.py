content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()
lines = content.split('\n')
print(f'Total lines: {len(lines)}')
print(f'Last 20 lines:')
for i, line in enumerate(lines[-20:], len(lines)-19):
    print(f'{i}: {repr(line)}')