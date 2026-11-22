content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()
lines = content.split('\n')
for i in range(1525, 1535):
    print(f'{i}: {repr(lines[i])}')