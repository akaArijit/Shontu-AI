content = open(r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\web\src\components\BenchmarkClient.tsx', 'r', encoding='utf-8').read()

# Print the exact lines around the issue
lines = content.split('\n')
for i, line in enumerate(lines[1460:1475], 1465):
    print(f'{i}: {repr(line)}')